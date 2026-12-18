"""Audit H028 stop censoring, matched peaks, contact records and trace data."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from math import isclose, copysign, sqrt
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_travel'))
from extend import (cfg, settings, read, digest, controls, model, num, write_table, design,
                    hardware, label, bound_mount)


def near(x,y):
    assert isclose(float(x),float(y),abs_tol=1e-9,rel_tol=1e-9),(x,y)


def extreme(rows,col,fn,scale=1):
    values=[float(r[col])*scale for r in rows if r[col]!='']
    return fn(values) if values else None


def check_clearance(row):
    """Check the endpoint samples and every interior stationary point of the stroke cubic."""
    name=row['mount']
    params=hardware(int(name[1:3])/100,int(name[4:])/100)
    with bound_mount(params,int(row['phase_deg'])) as case:
        hist,_,stop=model.simulate(case,num['extra_s']/2,1)
        assert not stop
        peak=max(p.u[3] for p in hist)
        for p,q in zip(hist,hist[1:]):
            h=q.t-p.t
            x,y=p.u[3],q.u[3]
            v,w=p.u[7]*h,q.u[7]*h
            # Evaluate s(f) = x + v f + b f^2 + a f^3 on the unit interval.
            a,b=2*(x-y)+v+w,3*(y-x)-2*v-w
            disc=b*b-3*a*v
            if disc<0:
                continue
            u=-b-copysign(sqrt(disc),b)
            for f in (u/(3*a) if a else 0,v/u if u else 0):
                if 0<f<1:
                    peak=max(peak,x+f*(v+f*(b+f*a)))
        margin=case.compression-peak
        change=abs(margin-float(row['extra_clearance_m']))
        assert margin>change
        print(name,row['phase_deg'],f'clearance {margin*1e6:.6f} um, change {change*1e6:.6f} um')


def check_phases(path,runs,checks):
    rows=read(path/'phase_checks.csv')
    expected=set()
    for mount in ('C37D10','C48D50'):
        for d in cfg['phase_deg']:
            expected.add((mount,d))
            left=checks[f'{mount}_P{d:03d}']['outcome']
            right=checks[f'{mount}_P{(d+45)%360:03d}']['outcome']
            if left!=right:
                expected.update((mount,a) for a in range(d+5,d+45,5))
    assert len(rows)==len(expected)==48
    for r in rows:
        d=int(r['phase_deg'])
        expected.remove((r['mount'],d))
        if d in cfg['phase_deg']:
            key=f"{r['mount']}_P{d:03d}"
            assert r['source']=='refined' and checks[key]['outcome']==r['outcome']
            near(r['observed_max_m'],runs[key][-1]['stroke_max_m'])
        else:
            assert r['source']=='additional'
        assert r['verified']=='True' and r['stop']==r['extra_stop']
        near(r['step_s'],num['fine_s'])
        near(r['extra_step_s'],num['extra_s'])
        near(r['change_m'],abs(float(r['observed_max_m'])-float(r['extra_peak_m'])))
        near(r['extra_clearance_m'],model.pad['compression_m']-float(r['extra_peak_m']))
        assert 0<=float(r['extra_peak_s'])<=1/model.freq
        for field,limit in [('event_change_s','event_s'),('load_change','peak_relative'),
                            ('travel_change_m','travel_m'),('change_m','travel_m'),
                            ('energy_error','balance_relative')]:
            assert 0<=float(r[field])<=num[limit]
        if r['outcome']=='complete':
            assert not r['stop'] and float(r['extra_clearance_m'])>float(r['change_m'])
            near(r['duration_s'],cfg['cycles']/model.freq)
            for field in ('repeat_m','repeat_m_s'):
                assert float(r[field])<=num[field]
            if float(r['extra_clearance_m'])<num['travel_m']:
                check_clearance(r)
        else:
            assert r['outcome']=='censored' and r['stop']=='compression'
            assert float(r['stop_shift_s'])<=num['event_s']
            near(r['extra_clearance_m'],0)
            near(r['stop_shift_s'],abs(float(r['duration_s'])-float(r['extra_peak_s'])))
    print('Verified 16 repeated phases and 32 additional C diagnostics.')


def audit(path):
    refined=path.name=='refined'
    parent=path.parent if refined else path
    for file,sha in json.loads((parent/'inputs.json').read_text())['sha256'].items():
        assert digest(ROOT/file)==sha,file
    regression=read(parent/'regression.csv')
    assert len(regression)==4 and {(r['run'],float(r['step_s'])) for r in regression}=={
        (key,num[grid]) for key in ('B_P000','C25D25_P000') for grid in ('medium_s','fine_s')}
    assert extreme(regression,'abs_peak_difference_N',max)<1e-6
    ref=controls()
    mounts=settings()
    if refined:
        assert json.loads((path/'inputs.json').read_text())==dict(
            source_sha256=digest(ROOT/'simulation/rail_travel/refine.py'),
            parent_inputs=digest(parent/'inputs.json'),parent_summary=digest(parent/'summary.csv'))
        mounts={f'C{i:02d}D{z:02d}':hardware(i/100,z/100)
                for start,z in [(36,10),(41,25),(46,50)] for i in range(start,start+4)}
    runs=defaultdict(list)
    for row in read(path/'runs.csv'):
        runs[row['run']].append(row)
    checks={r['run']:r for r in read(path/'refinement.csv') if r['final']=='True'}
    events=defaultdict(list)
    for e in read(path/'events.csv'):
        events[e['run']].append(e)
    pairs=read(path/'pairs.csv')
    assert len(pairs)==len(runs)==len(mounts)*8 and runs.keys()==checks.keys()==events.keys()
    assert {p['run'] for p in pairs}==runs.keys()
    groups=defaultdict(list)
    terminal=Counter()
    for p in pairs:
        key=p['run']
        assert key==f"{p['mount']}_P{int(p['phase_deg']):03d}"
        a,b=runs[key][-2:]
        near(a['step_s'],num['medium_s'])
        near(b['step_s'],num['fine_s'])
        ch=checks[key]
        assert b['retained']=='True' and sum(x['retained']=='True' for x in runs[key])==1
        assert p['outcome']==ch['outcome'] and p['stop']==b['stop']
        for k,v in mounts[p['mount']].items():
            near(p[k],v)
        assert p['phase_deg']==b['base_phase_deg'] and float(b['speed_m_s'])==cfg['speed_m_s']
        rigid=ref[int(p['phase_deg']),num['fine_s']]
        assert p['B_run']==rigid['run']
        near(p['B_peak_N'],rigid['peak_N'])
        near(b['az_max_m_s2'],float(b['peak_N'])/model.m-model.g)
        near(b['peak_N'],p['observed_peak_N'])
        near(b['duration_s'],p['duration_s'])
        near(b['az_max_m_s2'],p['observed_az_m_s2'])
        near(b['gear_max_m'],float(p['observed_gear_mm'])/1000)
        near(b['stroke_min_m'],float(p['observed_min_mm'])/1000)
        near(b['stroke_max_m'],float(p['observed_max_mm'])/1000)
        near(b['min_mount_N'],p['observed_min_R_N'])
        if p['outcome']!='unresolved':
            assert ch['sequence_same']=='True'
            for col,lim in [('load_change','peak_relative'),('travel_change_m','travel_m'),
                            ('event_change_s','event_s')]:
                assert float(ch[col])<=num[lim]
            for run in (a,b):
                assert float(run['energy_error'])<=num['balance_relative']
        active=set()
        count=0
        previous=-1.
        for e in events[key]:
            t=float(e['elapsed_s'])
            assert previous<=t<=float(b['duration_s'])+1e-9
            previous=t
            if e['event']=='strike':
                assert e['foot'] not in active and float(e['gap_rate_m_s'])<0
                if t>0 and not active:
                    count+=1
                active.add(e['foot'])
            else:
                assert e['event']=='release' and float(e['gap_rate_m_s'])>0
                active.remove(e['foot'])
        assert count==int(b['recontacts'])
        if p['outcome']=='complete':
            assert ch['passed']=='True' and len(active)==4 and not b['stop']
            for r in (a,b):
                assert r['status']=='resolved' and float(r['min_clearance_m'])>0
                near(r['duration_s'],float(r['cycles'])/model.freq)
                assert float(r['repeat_m'])<=num['repeat_m'] and float(r['repeat_m_s'])<=num['repeat_m_s']
            previous_B=ref[int(p['phase_deg']),num['medium_s']]
            for name,field in [('whole','peak_N'),('first','first_N')]:
                eta=float(b[field])/float(rigid[field])
                prior=float(a[field])/float(previous_B[field])
                near(p['eta_'+name],eta)
                near(p[name+'_grid_shift'],abs(eta-prior))
                assert p[name+'_rank']==(label(eta) if label(eta)==label(prior) else 'withheld')
            if b['later_N']:
                assert float(b['later_s'])>=float(b['first_recontact_s'])
                near(b['peak_N'],max(float(b['later_N']),float(b['first_N'])))
        else:
            assert not p['eta_first'] and not p['eta_whole']
            assert p['first_rank']==p['whole_rank']=='withheld'
            if p['outcome']=='censored':
                assert a['stop']==b['stop'] and a['stop']
                dt=abs(float(a['duration_s'])-float(b['duration_s']))
                near(dt,ch['stop_change_s'])
                assert dt<=num['event_s']
                assert bool(active)==(float(b['end_gap_min_m'])<0)
                if not active:
                    near(b['end_load_N'],0)
                    terminal['clear after recontact' if count else 'clear before recontact']+=1
                else:
                    assert count and float(b['end_load_N'])>0
                    terminal['loaded after recontact']+=1
                for r in (a,b):
                    near(r['min_clearance_m'],0)
                    if r['stop']=='compression':
                        near(r['end_s_m'],model.pad['compression_m'])
                        assert float(r['end_sd_m_s'])>0
                    elif r['stop']=='extension':
                        near(r['end_s_m'],-model.pad['extension_m'])
                        assert float(r['end_sd_m_s'])<0
                    else:
                        near(r['end_gap_min_m'],-model.limit)
        groups[p['mount']].append(p)
    if refined:
        check_phases(parent,runs,checks)
    else:
        check_traces(path,mounts,runs)
    print('Verified inputs, two-grid checks, events, matched loads and censoring.')
    print(Counter(p['outcome'] for p in pairs))
    print('At first travel limit',dict(terminal))
    return summarize(mounts,groups)


def check_traces(path,mounts,runs):
    samples=defaultdict(list)
    with gzip.open(path/'traces.csv.gz','rt') as f:
        for sample in csv.DictReader(f):
            near(sample['az_m_s2'],float(sample['F1_N'])/model.m-model.g)
            samples[sample['run']].append(sample)
    assert samples.keys()=={f'{key}_P{d:03d}' for key in mounts for d in design['trace_phases_deg']}
    for name,series in samples.items():
        r=runs[name][-1]
        near(series[-1]['elapsed_s'],min(cfg['trace_s'],float(r['duration_s'])))
        if float(r['peak_s'])<=cfg['trace_s']:
            near(extreme(series,'F1_N',max),r['peak_N'])
        if r['stop'] and float(r['duration_s'])<=cfg['trace_s']:
            near(series[-1]['s_m'],r['end_s_m'])
            near(series[-1]['F1_N'],r['end_load_N'])
    print('Verified all 63 early traces.')


def summarize(mounts,groups):
    summary=[]
    for mount,params in mounts.items():
        group=groups[mount]
        assert sorted(int(x['phase_deg']) for x in group)==cfg['phase_deg']
        good=[r for r in group if r['outcome']=='complete']
        cens=[r for r in group if r['outcome']=='censored']
        all_good=len(good)==len(group)
        stats=dict(mount=mount,**params,complete=len(good),censored=len(cens),
                   unresolved=len(group)-len(good)-len(cens),
                   stop_phases_deg='|'.join(x['phase_deg'] for x in cens),
                   first_stop_ms=extreme(cens,'duration_s',min,1000),
                   last_stop_ms=extreme(cens,'duration_s',max,1000),
                   min_observed_R_N=extreme(group,'observed_min_R_N',min),
                   negative_R=sum(float(r['observed_min_R_N'])<0 for r in group),
                   all_eight_complete=all_good)
        for name,field,fn in [('eta_min','eta_whole',min),('eta_max','eta_whole',max),
                              ('worst_N','observed_peak_N',max),('max_mm','observed_max_mm',max),
                              ('min_mm','observed_min_mm',min),('max_leg_mm','observed_gear_mm',max),
                              ('max_az_m_s2','observed_az_m_s2',max)]:
            stats[name]=extreme(good,field,fn) if all_good else None
        summary.append(stats)
    return summary


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('summary',type=Path)
    args=parser.parse_args()
    write_table(args.summary,audit(args.folder))
