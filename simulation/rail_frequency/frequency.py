"""H031. Match local peak speed, then compare fixed-track heave with and without pitch."""
import argparse
import cmath
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import csv
import gzip
import io
import json
from math import isclose,pi,ceil
from pathlib import Path
import platform
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'simulation/rail_travel'))
import extend
from extend import batch, cfg, read, model, metrics, num, write_table, digest
CONFIG=ROOT/'config/rail_frequency/frequency.json'
plan=json.loads(CONFIG.read_text())
base=ROOT/'data/rail_grid'
parent=ROOT/'data/rail_mass/inputs.json'
f0=plan['reference_Hz']
U=model.rail['speed_m_s']
track=model.rail['track_peak_m']
omega0=2*pi*f0
v0=omega0*abs(model.carrier.gains(U,U/f0)[0])*track
mount=batch.settings()[plan['mount']]
phases=cfg['phase_deg']
levels=[num['medium_s'],num['fine_s'],num['extra_s'],num['extra_s']/2]


def near(x,y):
    assert isclose(float(x),float(y),abs_tol=1e-10,rel_tol=1e-9),(x,y)


def tag(family,f,d,kind):
    return f'{family}{round(1000*f):04d}_{kind}_P{d:03d}'


def jobs():
    return [(family,f,d) for family in plan['families'] for f in plan['frequency_Hz']
            if not (family=='H' and f==f0) for d in phases]


@contextmanager
def excitation(family,f):
    """Bind the input only. Leave the oscillator's physical parameters unchanged."""
    assert family in plan['families'] and f in plan['frequency_Hz']
    w=2*pi*f
    assert f<=model.rail['max_Hz'] and .005<=f/U<=.5
    old=model.freq,model.w,model.Z,model.LT,metrics.freq,metrics.w,cfg['check_cycles']
    try:
        model.freq=metrics.freq=f
        model.w=metrics.w=w
        cfg['check_cycles']=round(f*plan['early_s'])
        if family=='M':
            # The pilot multiplies Z by its track amplitude, so this gives the prescribed phasor.
            model.Z,model.LT=complex(v0/(w*track)),0j
        else:
            z,lt=model.carrier.gains(U,U/f)
            model.Z,model.LT=z,lt if family=='R' else 0j
        yield
    finally:
        model.freq,model.w,model.Z,model.LT,metrics.freq,metrics.w,cfg['check_cycles']=old


def landing(kind,d):
    obj=model.Landing(kind,phase=d,speed=cfg['speed_m_s'],zeta=mount['zeta'])
    near(model.mp,mount['pad_kg'])
    near(model.kp,mount['K_N_m'])
    near(obj.cp,mount['C_N_s_m'])
    return obj


def inputs(family,f):
    with excitation(family,f):
        c=landing('C',0)
        b=landing('B',0)
        w=model.w
        r=w/model.wp
        zeta=mount['zeta']
        transfer=(1+2j*zeta*r)/(1-r*r+2j*zeta*r)
        near(abs(c.base-c.stroke-c.base*transfer),0)
        near(abs(b.base-c.base),0)
        near(abs(b.pitch-c.pitch),0)
        near(c.base.imag,0)
        assert c.base.real>0 and c.roll==0j
        if family=='M':
            near(w*abs(c.base),v0)
        if family!='R':
            assert c.pitch==0j
        bound=max(w*abs(case.base-case.stroke+x*case.pitch) for x,y in model.feet for case in (b,c))
        assert bound<cfg['speed_m_s']
        for dt in levels:
            near(f*dt*round(1/(f*dt)),1)
        for t in (plan['early_s'],plan['duration_s']):
            near(round(t*f),t*f)
            assert round(t*f)>=3
        return dict(family=family,f_Hz=f,r=r,zeta=zeta,pad_kg=model.mp,K_N_m=model.kp,C_N_s_m=c.cp,
                    rail_wavelength_m=U/f if family!='M' else None,track_peak_mm=1000*track if family!='M' else None,
                    base_mm=1000*abs(c.base),base_speed_mm_s=1000*w*abs(c.base),
                    base_acc_m_s2=w*w*abs(c.base),speed_ratio=c.speed/(w*abs(c.base)),
                    pitch_mrad=1000*abs(c.pitch),pitch_phase_rad=cmath.phase(c.pitch) if c.pitch else None,
                    empty_stroke_mm=1000*abs(c.stroke),pad_speed_mm_s=1000*w*abs(c.base-c.stroke),
                    max_free_tip_m_s=bound,cycles=round(f*plan['duration_s']))


def preflight():
    for file,sha in json.loads(parent.read_text())['sha256'].items():
        assert digest(ROOT/file)==sha,file
    assert ROOT/plan['reference']==batch.CONFIG and cfg['trace_s']==plan['trace_s']
    near(f0,model.freq)
    near(mount['r'],omega0/model.wp)
    near(mount['pad_kg'],model.mp)
    design=[inputs(family,f) for family in plan['families'] for f in plan['frequency_Hz']]
    assert len(design)==18 and len(jobs())==136
    for h in [q for q in design if q['family']=='H']:
        r=next(q for q in design if q['family']=='R' and q['f_Hz']==h['f_Hz'])
        for col in ('base_mm','base_speed_mm_s','empty_stroke_mm','pad_speed_mm_s'):
            near(h[col],r[col])
        if h['f_Hz']==f0:
            near(h['base_speed_mm_s'],1000*v0)
    return design


def solve(job):
    family,f,d=job
    members='BC'
    result={k:dict(fields=dict(run=tag(family,f,d,k),family=family,f_Hz=f,phase_deg=d),
                   rows=[],checks=[]) for k in members}
    with excitation(family,f):
        cases={k:landing(k,d) for k in members}
        for duration in (plan['duration_s'],2*plan['duration_s']):
            cycles=round(duration*f)
            last={}
            for dt in levels:
                timeouts=False
                for k in members:
                    item=result[k]
                    capture=d in plan['trace_phase_deg'] and dt!=levels[0]
                    row,events,trace=extend.grid(cases[k],dt,cycles,capture)
                    assert row['kind']==k
                    item['rows'].append(row)
                    item.update(events=events,trace=trace)
                    timeouts |= 'timeout' in row['status']
                    if k in last:
                        item['checks'].append(extend.compare(last[k],(row,events)))
                    last[k]=(row,events)
                if dt!=levels[0] and (timeouts or all(result[k]['checks'][-1]['outcome']!='unresolved' for k in members)):
                    break
            if not timeouts:
                break
    return result


def compare_reference(result,old):
    comparisons=[]
    for k,item in result.items():
        deg=item['fields']['phase_deg']
        prior=f"{'B' if k=='B' else plan['mount']}_P{deg:03d}"
        for row in item['rows'][:2]:
            orig=old[prior,row['step_s']]
            assert orig['status']==row['status']=='resolved'
            assert orig['first_feet']==row['first_feet']
            for col in ('speed_m_s','contact_s','first_N','peak_N','peak_s','stroke_max_m',
                        'stroke_min_m','gear_max_m','recontacts','closing_m_s'):
                near(orig[col],row[col])
            comparisons.append(dict(run=item['fields']['run'],source=prior,step_s=row['step_s'],
                                    peak_difference_N=abs(row['peak_N']-float(orig['peak_N']))))
    return comparisons


def run(out,workers):
    design=preflight()
    old={(r['run'],float(r['step_s'])):r for r in read(base/'runs.csv')}
    out.mkdir(parents=True,exist_ok=False)
    write_table(out/'inputs.csv',design)
    first=('R',f0,0)
    rows,checks,events,overlap=[],[],[],[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        test=pool.submit(solve,first).result()
        overlap.extend(compare_reference(test,old))
        print('H027 rigid and passive references reproduced at both time steps.',flush=True)
        tasks=jobs()
        others=iter(pool.map(solve,[x for x in tasks if x!=first]))
        with gzip.GzipFile(filename=str(out/'traces.csv.gz'),mode='xb',mtime=0) as gz:
            with io.TextIOWrapper(gz,newline='') as handle:
                writer=csv.writer(handle)
                writer.writerow(['run','elapsed_s','F1_N','s_m','sd_m_s','az_m_s2','gap_min_m'])
                for i,task in enumerate(tasks,1):
                    family,f,d=task
                    result=test if task==first else next(others)
                    if family=='R' and f==f0 and d!=0:
                        overlap.extend(compare_reference(result,old))
                    for k,item in result.items():
                        fields=item['fields']
                        assert fields['run']==tag(family,f,d,k)
                        for row in item['rows']:
                            rows.append(dict(**fields,retained=row is item['rows'][-1],**row))
                        for ch in item['checks']:
                            checks.append(dict(**fields,final=ch is item['checks'][-1],**ch))
                        events.extend(dict(**fields,**e) for e in item['events'])
                        for pt in item['trace']:
                            writer.writerow([fields['run'],*(format(x,'.12g') for x in pt)])
                    if i%8==0:
                        print(family,f,Counter(r['outcome'] for r in checks if r['final'] and
                              r['family']==family and r['f_Hz']==f),flush=True)
    assert len(overlap)==32
    for stem,records in [('runs',rows),('refinement',checks),('events',events),('regression',overlap)]:
        write_table(out/(stem+'.csv'),records)
    paths=[Path(__file__),CONFIG,parent,*(ROOT/k for k in json.loads(parent.read_text())['sha256'])]
    meta=dict(python=platform.python_version(),sha256={str(k.resolve().relative_to(ROOT)):digest(k) for k in paths})
    (out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(Counter(r['outcome'] for r in checks if r['final']))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.out,args.workers)
