"""H027 deterministic rail grid. Use isolated processes for H025 module bindings."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import csv
import gzip
import hashlib
import io
import json
from math import isclose
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT/'simulation/rail_pilot'
sys.path.insert(0, str(PILOT))
import model
import metrics
from run import write_table, label

CONFIG = ROOT/'config/rail_grid/first_batch.json'
cfg = json.loads(CONFIG.read_text())
old = ROOT/'data/rail_pilot'
screen = ROOT/cfg['screen']
num = model.num


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def settings():
    mounts = {}
    for row in read(screen):
        mu, r, zeta = (float(row[k]) for k in ('mu','r','zeta'))
        if mu != cfg['mu'] or r not in cfg['r'] or zeta not in cfg['zeta']:
            continue
        assert row['screen']=='candidate' and row['optional_preload_cap_ok']=='True'
        assert row['fixed_1p0_m_s']=='bounded'
        mass = float(row['pad_kg'])
        wp = model.w/r
        # Recover full precision from the dimensionless grid. The CSV is rounded.
        stiffness = mass*wp**2
        damping = 2*zeta*mass*wp
        assert isclose(model.m/mass,mu,rel_tol=1e-10)
        assert isclose(stiffness,float(row['K_N_m']),rel_tol=1e-10)
        assert isclose(damping,float(row['C_N_s_m']),rel_tol=1e-10)
        key = f'C{round(100*r):02d}D{round(100*zeta):02d}'
        assert key not in mounts
        mounts[key] = dict(mu=mu,r=r,zeta=zeta,pad_kg=mass,K_N_m=stiffness,
                           C_N_s_m=damping,empty_peak_mm=float(row['empty_peak_mm']))
    assert len(mounts)==len(cfg['r'])*len(cfg['zeta'])==12
    return mounts


@contextmanager
def bound_mount(params, phase):
    """H025 reads constants from two modules. Bind both for one complete solve.

    Single-threaded per process. Restore all constants even on an exception.
    """
    previous = model.mp, model.kp, model.wp, metrics.mp, metrics.kp
    try:
        if params is None:
            yield model.Landing('B',phase=phase,speed=cfg['speed_m_s'])
        else:
            model.mp = metrics.mp = params['pad_kg']
            model.kp = metrics.kp = params['K_N_m']
            model.wp = model.w/params['r']
            case = model.Landing('C',phase=phase,speed=cfg['speed_m_s'],zeta=params['zeta'])
            assert isclose(case.cp,params['C_N_s_m'],rel_tol=1e-12)
            assert isclose(abs(case.stroke)*1000,params['empty_peak_mm'],rel_tol=1e-10)
            yield case
    finally:
        model.mp, model.kp, model.wp, metrics.mp, metrics.kp = previous


def simulate_grid(case, dt, cycles, trace):
    hist, initial, stop = model.simulate(case,dt,cycles)
    full, events = metrics.summary(case,dt,hist,initial,stop)
    n = round(cfg['check_cycles']/(model.freq*dt))
    if len(hist)>n:
        early = hist[:n+1]
        dx,dv,ok = metrics.recurrence(early,round(1/(dt*model.freq)))
        full.update(early_repeat_m=dx,early_repeat_m_s=dv,early_repeated=ok,
                    early_peak_N=max(p.force for p in early))
    else:
        full.update(early_repeat_m=None,early_repeat_m_s=None,early_repeated=False,
                    early_peak_N=None)
    full['stop'] = stop
    full['min_clearance_m'] = min(case.extension+full['stroke_min_m'],
                                  case.compression-full['stroke_max_m'],
                                  model.limit-full['gear_max_m'])
    full['max_abs_angle_rad'] = max(max(abs(p.u[1]),abs(p.u[2])) for p in hist)
    full['max_foot_N'] = max(full[f'N{i}_max_N'] for i in range(1,5))
    full['peak_stroke_s'] = max(hist,key=lambda p:p.u[3]).t-hist[0].t
    samples = []
    if trace:
        for p in hist[:round(cfg['trace_s']/dt)+1]:
            samples.append((p.t-hist[0].t,p.force,p.u[3],p.u[7],-min(0,min(p.gaps)),p.rhs[4]))
    return full,events,samples


def run_one(job):
    key,params,phase = job
    data = []
    comparisons = []
    with bound_mount(params, phase) as case:
        for level in ('medium_s','fine_s','extra_s'):
            row,ev,trace = simulate_grid(case,num[level],cfg['cycles'],phase==0 and level!='medium_s')
            data.append((row,ev))
            if len(data)>1:
                check = metrics.refinement(*data[-2:])
                check.update(from_s=data[-2][0]['step_s'],to_s=row['step_s'])
                comparisons.append(check)
                if check['passed'] or row['stop'] or 'timeout' in row['status']:
                    break
    tag = f'{key}_P{phase:03d}'
    fields = dict(run=tag,mount=key,phase_deg=phase)
    return dict(fields=fields,rows=[r for r,e in data],events=ev,trace=trace,checks=comparisons)


def compare_pilot(result, archive):
    key = result['fields']['mount']
    phase = result['fields']['phase_deg']
    if key=='B' or key=='C25D25':
        name = key[0]+str(phase)
    elif phase==0 and key in ('C25D10','C25D50'):
        name = {'C25D10':'CD0.1','C25D50':'CD0.5'}[key]
    else:
        return []
    checks = []
    for row in result['rows'][:2]:
        ref = archive[name,row['step_s']]
        assert ref['status']==row['status']=='resolved'
        assert ref['first_feet']==row['first_feet'] and int(ref['recontacts'])==row['recontacts']
        for col in ('peak_N','first_N','contact_s','first_end_s','peak_s','gear_max_m',
                    'stroke_min_m','stroke_max_m','az_max_m_s2','closing_m_s','energy_error'):
            assert isclose(float(ref[col]),row[col],rel_tol=1e-9,abs_tol=1e-10), (name,col)
        checks.append(dict(run=result['fields']['run'],pilot=name,step_s=row['step_s'],
                           abs_peak_diff_N=abs(row['peak_N']-float(ref['peak_N'])),
                           abs_stroke_diff_m=abs(row['stroke_max_m']-float(ref['stroke_max_m']))))
    return checks


def pair(b,c,mount):
    x,y = b['rows'][-1],c['rows'][-1]
    valid = b['checks'][-1]['passed'] and c['checks'][-1]['passed']
    row = dict(**c['fields'],**mount,rigid_run=b['fields']['run'],resolved=valid,
               B_step_s=x['step_s'],C_step_s=y['step_s'],B_peak_N=x['peak_N'],
               C_peak_N=y['peak_N'],C_az_max_m_s2=y['az_max_m_s2'],C_gear_m=y['gear_max_m'],
               C_min_m=y['stroke_min_m'],C_max_m=y['stroke_max_m'],C_min_mount_N=y['min_mount_N'],
               C_recontacts=y['recontacts'],C_peak_episode=y['peak_episode'])
    for metric,col in [('first','first_N'),('whole','peak_N')]:
        eta = y[col]/x[col]
        other = c['rows'][-2][col]/b['rows'][-2][col]
        row['eta_'+metric] = eta if valid else None
        row[metric+'_rank'] = label(eta) if valid and label(eta)==label(other) else 'unresolved'
        row[metric+'_grid_shift'] = abs(eta-other)
    return row


def save(out, mounts, all_runs, regression):
    rows,events,checks,pairs = [],[],[],[]
    with gzip.GzipFile(filename=str(out/'early.csv.gz'),mode='xb',mtime=0) as z:
        with io.TextIOWrapper(z,newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['run','elapsed_s','F1_N','stroke_m','stroke_rate_m_s','leg_max_m','az_m_s2'])
            for (key,phase),res in all_runs.items():
                fields = res['fields']
                for r in res['rows']:
                    rows.append(dict(**fields,retained=r is res['rows'][-1],**r))
                events.extend(dict(**fields,**e) for e in res['events'])
                checks.extend(dict(**fields,final=x is res['checks'][-1],**x) for x in res['checks'])
                for sample in res['trace']:
                    writer.writerow([fields['run'],*(format(v,'.12g') for v in sample)])
                if key!='B':
                    pairs.append(pair(all_runs['B',phase],res,mounts[key]))
    for name,table in [('runs',rows),('events',events),('refinement',checks),
                       ('pairs',pairs),('pilot_comparison',regression)]:
        write_table(out/(name+'.csv'),table)
    src = [Path(__file__),CONFIG,screen,old/'runs.csv',old/'inputs.json',
           *(ROOT/name for name in json.loads((old/'inputs.json').read_text())['sha256'])]
    metadata = dict(python=platform.python_version(),sha256={
        str(p.resolve().relative_to(ROOT)):digest(p) for p in src})
    (out/'inputs.json').write_text(json.dumps(metadata,indent=2)+'\n')


def main(out, workers):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    for name,expected in json.loads((old/'inputs.json').read_text())['sha256'].items():
        assert digest(ROOT/name)==expected, name
    archive = {(r['run'],float(r['step_s'])):r for r in read(old/'runs.csv')
               if int(r['planned_cycles'])==cfg['cycles']}
    mounts = settings()
    out.mkdir(parents=True,exist_ok=False)
    jobs = [('B',None,0),('C25D25',mounts['C25D25'],0)]
    jobs.extend((key,params,phase) for key,params in [('B',None),*mounts.items()]
                for phase in cfg['phase_deg'] if phase!=0 or key not in ('B','C25D25'))
    results, regression = {},[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for subset in (jobs[:2],jobs[2:]):
            for job,res in zip(subset,pool.map(run_one,subset)):
                results[job[0],job[2]] = res
                regression.extend(compare_pilot(res,archive))
                if not res['checks'][-1]['passed']:
                    print('Unresolved',res['fields'],res['rows'][-1]['status'],flush=True)
                if len(results)%10==0:
                    print('Histories checked:',len(results),flush=True)
            if len(results)==2:
                assert len(regression)==4
                print('Pilot B0 and C0 reproduced on both grids. Starting batch.',flush=True)
    assert len(results)==104 and len(regression)==36
    save(out,mounts,results,regression)
    print('Saved',out)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    main(args.output,args.workers)
