"""Materialize a complete experiment only after all planned solves succeed."""
from collections import defaultdict
import json
import platform
from statistics import median
import sys
from pathlib import Path
from controls import ROOT, design, batch, jobs, pairs, keys, medium, fine, extra, metrics, write
from verify import checks as independent_checks


def archive():
    old = {}
    for name,prefix in [('rail_grid','V100_'),('rail_speed','')]:
        for row in batch.read(ROOT/f'data/{name}/runs.csv'):
            key = prefix+row['run'],float(row['step_s'])
            assert key not in old
            old[key] = row
    return old


def contrast(a,b,c,d):
    rigid,passive = b-a,c-d
    g0,gv = a-d,b-c
    assert abs(gv-g0-(rigid-passive))<1e-10 and b>0
    return dict(G0_N=g0,Gv_N=gv,I_N=gv-g0,rigid_motion_N=rigid,passive_motion_N=passive,
                peak_ratio_C_B=c/b,reduction_pct=100*(1-c/b))


def assemble(raw,out):
    old = archive()
    events = defaultdict(list)
    rows,trace,checks = {},[],[]
    for i,(name,kind,mount,phase,speed,dt) in enumerate(jobs(False)):
        row,ev,tr = json.loads((raw/f'{i:04d}.json').read_text())
        assert (row['run'],row['kind'],row['mount'],row['base_phase_deg'],
                row['speed_m_s'],row['step_s'])==(name,kind,mount,phase,speed,dt)
        assert not row['stop'] and row['status']=='resolved'
        key = name,dt
        assert key not in rows
        rows[key]=row
        events[key]=ev
        trace.extend(tr)
        if key in old:
            assert abs(row['peak_N']-float(old[key]['peak_N']))<1e-7
        if phase is None and dt!=medium or dt==extra:
            def sample(step):
                r=rows[name,step].copy()
                if not mount:
                    r.update(stroke_min_m=0.,stroke_max_m=0.)
                return r,events[name,step]
            check=metrics.refinement(sample(2*dt),sample(dt))
            assert check['passed'],(key,check)
            checks.append(dict(run=name,step_s=dt,**check))

    contrasts=[]
    groups=defaultdict(list)
    for p in pairs:
        names=keys(p)
        step=extra if p['run']==design['special'] else fine
        high=[rows[n,step] for n in names]
        low=[rows.get((n,2*step),old.get((n,2*step))) for n in names]
        x=[r['peak_N'] for r in high]
        y=[float(r['peak_N']) for r in low]
        final,previous=contrast(*x),contrast(*y)
        scale=sum(abs(v-u) for v,u in zip(x,y))
        a,b,c,d=high
        r=dict(run=p['run'],mount=p['mount'],phase_deg=p['phase_deg'],speed_m_s=p['speed_m_s'],
               step_s=step,**{k+'_run':n for k,n in zip('ABCD',names)},
               **{k+'_N':v for k,v in zip('ABCD',x)},**final,
               previous_I_N=previous['I_N'],I_change_N=final['I_N']-previous['I_N'],
               peak_change_sum_N=scale,within_step_scale=abs(final['I_N'])<=scale,
               previous_pct=previous['reduction_pct'],contact_C_minus_B_s=c['contact_s']-b['contact_s'],
               C_minus_D_leg_N=c['max_foot_N']-d['max_foot_N'],
               C_minus_D_returns=c['recontacts']-d['recontacts'],
               C_minus_D_down_mm=1000*(c['stroke_max_m']-d['stroke_max_m']),
               B_minus_A_returns=b['recontacts']-a['recontacts'])
        f,g = final['reduction_pct'],previous['reduction_pct']
        r['direction']='lower' if min(f,g)>.5 else 'higher' if max(f,g)<-.5 else 'undecided'
        contrasts.append(r)
        groups[p['mount'],p['speed_m_s']].append(r)
    summary=[]
    for (mount,speed),group in groups.items():
        assert len(group)==8
        s=dict(mount=mount,speed_m_s=speed,n=len(group),
               within_step_scale=sum(p['within_step_scale'] for p in group))
        for k in ('G0_N','Gv_N','I_N','I_change_N','peak_change_sum_N','C_minus_D_leg_N',
                  'C_minus_D_returns','C_minus_D_down_mm','contact_C_minus_B_s'):
            for f in (min,median,max):
                s[f.__name__+'_'+k]=f(r[k] for r in group)
        summary.append(s)
    independent = independent_checks()
    out.mkdir()
    write(out/'independent.csv',independent)
    for kinds,filename in [('AD','stationary_runs'),('BC','moving_runs')]:
        write(out/(filename+'.csv'),[r for r in rows.values() if r['kind'] in kinds])
    for name,table in [('reference',trace),('refinement',checks),('factorial_pairs',contrasts),
                       ('summary',summary),('events',[e for seq in events.values() for e in seq])]:
        write(out/(name+'.csv'),table)
    (out/'exclusions.csv').write_text('run,reason\n')
    paths = [ROOT/'config/rail_controls/design.json',ROOT/design['pilot'],ROOT/design['cases'],
             ROOT/'config/rail_grid/first_batch.json',batch.screen,ROOT/'docs/dynamics/check_carriers.py']
    paths += [ROOT/f'data/{n}/{s}.csv' for n in ('rail_grid','rail_speed') for s in ('runs','refinement')]
    paths += [ROOT/f'simulation/{n}.py' for n in ('rail_pilot/model','rail_pilot/metrics','rail_grid/batch',
                                                 'rail_controls/controls','rail_controls/assemble',
                                                 'rail_controls/verify')]
    manifest=dict(design=design,python=platform.python_version(),solver='H025 RK4, natural approach',
                  sha256={('data/rail_controls/'+p.name if p.parent==out else str(p.relative_to(ROOT))):batch.digest(p) for p in paths+sorted(out.glob('*.csv'))})
    (out/'inputs.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    assemble(Path(sys.argv[1]),Path(sys.argv[2]))
