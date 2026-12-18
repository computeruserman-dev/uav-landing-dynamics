"""H028. Extend H027 without changing the pilot or the first grid."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import io
import json
from math import isclose
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'simulation/rail_grid'))
import batch
from batch import model, metrics, num, read, write_table, digest, bound_mount, label

CONFIG = ROOT/'config/rail_travel/extension.json'
design = json.loads(CONFIG.read_text())
base = ROOT/'data/rail_grid'
cfg = batch.cfg


def hardware(r, zeta):
    mass = model.m/cfg['mu']
    wp = model.w/r
    spring = mass*wp**2
    damper = 2*zeta*mass*wp
    amplitude = abs(model.Z)*model.rail['track_peak_m']
    return dict(mu=cfg['mu'],r=r,zeta=zeta,pad_kg=mass,K_N_m=spring,C_N_s_m=damper,
                empty_peak_mm=1000*amplitude*mass*model.w**2/abs(complex(spring-mass*model.w**2,damper*model.w)),
                preload_mm=1000*mass*model.g/spring,static_mm=1000*model.m*model.g/spring)


def settings():
    assert ROOT/design['parent']==batch.CONFIG
    rows = {}
    for p in read(batch.screen):
        r, zeta = float(p['r']),float(p['zeta'])
        if float(p['mu'])!=cfg['mu'] or r not in design['r'] or zeta not in cfg['zeta']:
            continue
        assert p['screen']=='candidate' and p['optional_preload_cap_ok']=='False'
        params = hardware(r,zeta)
        for k,v in params.items():
            assert isclose(float(p['added_static_mm' if k=='static_mm' else k]),v,rel_tol=1e-10)
        rows[f'C{round(100*r):02d}D{round(100*zeta):02d}']=params
    assert len(rows)==21
    return rows


def grid(case,dt,cycles,capture):
    hist,initial,stop = model.simulate(case,dt,cycles)
    row,events = metrics.summary(case,dt,hist,initial,stop)
    last = hist[-1]
    n = round(cfg['check_cycles']/(model.freq*dt))
    first = row['first_recontact_s']
    after = None
    if first is not None:
        after = max((p for p in hist if p.t-hist[0].t>=first),key=lambda p:p.force)
    row.update(stop=stop,cycles=cycles,
               early_repeat=metrics.recurrence(hist[:n+1],round(1/(model.freq*dt)))[2]
               if len(hist)>n else None,
               later_N=after.force if after else None,
               later_s=after.t-hist[0].t if after else None,
               stroke_peak_s=max(hist,key=lambda p:p.u[3]).t-hist[0].t,
               end_s_m=last.u[3],end_sd_m_s=last.u[7],end_load_N=last.force,
               end_gap_min_m=min(last.gaps),end_gap_max_m=max(last.gaps),
               min_clearance_m=min(case.compression-row['stroke_max_m'],
                                   case.extension+row['stroke_min_m'],model.limit-row['gear_max_m']))
    trace=[]
    if capture:
        for p in hist[:round(cfg['trace_s']/dt)+1]:
            trace.append((p.t-hist[0].t,p.force,p.u[3],p.u[7],p.rhs[4],min(p.gaps)))
    return row,events,trace


def compare(a,b):
    x,y=a[0],b[0]
    check = metrics.refinement(a,b)
    stop_dt = None
    outcome = 'complete' if check['passed'] else 'unresolved'
    if x['stop'] and x['stop']==y['stop']:
        stop_dt = abs(x['duration_s']-y['duration_s'])
        clean = all(set(r['status'].split(',')) <= {r['stop'],'no_first_window'} for r in (x,y))
        if (clean and check['sequence_same'] and check['event_change_s']<=num['event_s']
                and stop_dt<=num['event_s'] and check['load_change']<=num['peak_relative']
                and check['travel_change_m']<=num['travel_m']):
            outcome = 'censored'
    check.update(from_s=x['step_s'],to_s=y['step_s'],cycles=y['cycles'],
                 stop_change_s=stop_dt,outcome=outcome)
    return check


def solve(job):
    key,params,phase=job
    all_rows,checks=[],[]
    with bound_mount(params,phase) as case:
        for cycles in (cfg['cycles'],2*cfg['cycles']):
            current=[]
            for level in ('medium_s','fine_s','extra_s'):
                row,events,trace=grid(case,num[level],cycles,phase in design['trace_phases_deg'] and level!='medium_s')
                current.append((row,events))
                all_rows.append(row)
                if len(current)>1:
                    checks.append(compare(*current[-2:]))
                    if checks[-1]['outcome']!='unresolved' or 'timeout' in row['status']:
                        break
            if 'timeout' not in row['status']:
                break
    return dict(fields=dict(run=f'{key}_P{phase:03d}',mount=key,phase_deg=phase),
                rows=all_rows,events=events,trace=trace,checks=checks)


def controls():
    refs = {r['run']:r for r in read(base/'refinement.csv') if r['final']=='True'}
    controls = {}
    for row in read(base/'runs.csv'):
        if row['kind']!='B':
            continue
        assert refs[row['run']]['passed']=='True' and row['status']=='resolved'
        assert float(row['speed_m_s'])==cfg['speed_m_s']
        controls[int(row['phase_deg']),float(row['step_s'])]=row
    assert len(controls)==16
    return controls


def pairing(res,p,refs):
    phase = res['fields']['phase_deg']
    x,y = res['rows'][-2:]
    b = refs[phase,num['fine_s']]
    prev = refs[phase,num['medium_s']]
    outcome = res['checks'][-1]['outcome']
    row = dict(**res['fields'], **p, B_run=b['run'],B_peak_N=float(b['peak_N']),
               outcome=outcome,stop=y['stop'],duration_s=y['duration_s'],
               observed_peak_N=y['peak_N'],observed_az_m_s2=y['az_max_m_s2'],
               observed_gear_mm=1000*y['gear_max_m'],observed_min_mm=1000*y['stroke_min_m'],
               observed_max_mm=1000*y['stroke_max_m'],observed_min_R_N=y['min_mount_N'],
               observed_recontacts=y['recontacts'])
    for metric,col in [('first','first_N'),('whole','peak_N')]:
        ratio = y[col]/float(b[col])
        other = x[col]/float(prev[col])
        row['eta_'+metric] = ratio if outcome=='complete' else None
        row[metric+'_rank'] = label(ratio) if outcome=='complete' and label(ratio)==label(other) else 'withheld'
        row[metric+'_grid_shift'] = abs(ratio-other) if outcome=='complete' else None
    return row


def main(out,workers):
    if not __debug__:
        raise SystemExit('Enable assertions')
    arch=json.loads((base/'inputs.json').read_text())
    for name,sha in arch['sha256'].items():
        assert digest(ROOT/name)==sha
    params=settings()
    refs=controls()
    archive={(r['run'],float(r['step_s'])):r for r in read(base/'runs.csv')}
    out.mkdir(parents=True,exist_ok=False)
    regression=[]
    rows,events,checks,pairs=[],[],[],[]
    jobs = [(k,p,d) for k,p in params.items() for d in cfg['phase_deg']]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for result in pool.map(solve,[('B',None,0),('C25D25',hardware(.25,.25),0)]):
            name = result['fields']['run']
            assert result['checks'][-1]['outcome']=='complete'
            for row in result['rows']:
                prior=archive[name,row['step_s']]
                for k in ('contact_s','first_N','peak_N','peak_s','stroke_max_m','gear_max_m','recontacts'):
                    assert isclose(float(prior[k]),row[k],rel_tol=1e-9,abs_tol=1e-10)
                regression.append(dict(run=name,step_s=row['step_s'],abs_peak_difference_N=abs(row['peak_N']-float(prior['peak_N']))))
        print('Both H027 references passed. Starting 168 paired comparisons.',flush=True)
        with gzip.GzipFile(filename=str(out/'traces.csv.gz'),mode='xb',mtime=0) as gz:
            with io.TextIOWrapper(gz,newline='') as f:
                writer=csv.writer(f)
                writer.writerow(['run','elapsed_s','F1_N','s_m','sd_m_s','az_m_s2','gap_min_m'])
                for res in pool.map(solve,jobs):
                    fields=res['fields']
                    for x in res['rows']:
                        rows.append(dict(**fields,retained=x is res['rows'][-1],**x))
                    for x in res['checks']:
                        checks.append(dict(**fields,final=x is res['checks'][-1],**x))
                    events.extend(dict(**fields,**e) for e in res['events'])
                    for sample in res['trace']:
                        writer.writerow([fields['run'],*(format(v,'.12g') for v in sample)])
                    pairs.append(pairing(res,params[fields['mount']],refs))
                    if len(pairs)%8==0:
                        print(fields['mount'],Counter(x['outcome'] for x in pairs[-8:]),flush=True)
    for name,data in [('runs',rows),('events',events),('refinement',checks),('pairs',pairs),('regression',regression)]:
        write_table(out/(name+'.csv'),data)
    paths=[Path(__file__),CONFIG,base/'runs.csv',base/'refinement.csv',base/'inputs.json',
           *(ROOT/k for k in arch['sha256'])]
    meta=dict(python=platform.python_version(),sha256={str(p.resolve().relative_to(ROOT)):digest(p) for p in paths})
    (out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(Counter(r['outcome'] for r in pairs))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    main(args.output,args.workers)
