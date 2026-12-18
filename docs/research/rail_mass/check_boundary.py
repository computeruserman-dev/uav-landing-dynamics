"""Verify the mass search, full-window checks, and small positive clearances."""
import argparse
from collections import defaultdict
from math import copysign,sqrt
from pathlib import Path
from audit import batch,cfg,model,near,num,read,index
from boundary import job


def clearance(row):
    i=round(100*float(row['pad_kg']))
    d=int(row['phase_deg'])
    _,p,_=job(i,d)
    with batch.bound_mount(p,d) as case:
        hist,_,stop=model.simulate(case,num['extra_s']/2,1)
        assert not stop
        peak=max(x.u[3] for x in hist)
        for x,y in zip(hist,hist[1:]):
            dt=y.t-x.t
            u,v=x.u[3],y.u[3]
            a,b=dt*x.u[7],dt*y.u[7]
            # s(f) = u + f*(a + f*(q + f*r)). Check both derivative roots.
            q=3*(v-u)-2*a-b
            r=2*(u-v)+a+b
            disc=q*q-3*a*r
            if disc>=0:
                h=-q-copysign(sqrt(disc),q)
                for f in (h/(3*r) if r else 0,a/h if h else 0):
                    if 0<f<1:
                        peak=max(peak,u+f*(a+f*(q+f*r)))
        gap=1000*(case.compression-peak)
        shift=abs(gap-float(row['early_clearance_mm']))
        assert gap>shift
        print(row['run'],f'clearance {gap:.9f} mm, change {shift:.3g} mm')


def verify(folder):
    trials=index(read(folder/'mass_search.csv'))
    all_rows=index(read(folder/'mass_checks.csv'))
    visited=set()
    ends=set()
    for d in cfg['phase_deg']:
        lo,hi=235,470
        while hi-lo>1:
            mid=(lo+hi)//2
            uid=f'G{mid:03d}_C25D10_P{d:03d}'
            x=trials[uid]
            visited.add(uid)
            near(x['pad_kg'],mid/100)
            assert x['stop'] in ('compression','')
            if x['stop']:
                lo=mid
            else:
                hi=mid
        ends.update([lo,hi])
        for i in (lo,hi):
            uid=f'G{i:03d}_C25D10_P{d:03d}'
            assert bool(all_rows[uid]['stop'])==(i==lo)
        print('Phase',d,'opposite endpoints',lo/100,hi/100)
    assert visited==trials.keys()
    assert all_rows.keys()=={f'G{i:03d}_C25D10_P{d:03d}' for d in cfg['phase_deg'] for i in ends}
    groups=defaultdict(list)
    for uid,x in all_rows.items():
        i=round(100*float(x['pad_kg']))
        d=int(x['phase_deg'])
        key,p,_=job(i,d)
        assert uid==f'{key}_P{d:03d}'
        for col,value in p.items():
            near(x[col],value)
        assert x['verified']==x['sequence_same']=='True'
        near(x['early_step_s'],num['extra_s'])
        for col,limit in [('travel_change_m','travel_m'),('load_change','peak_relative'),
                          ('energy_error','balance_relative'),('previous_energy_error','balance_relative'),
                          ('event_change_s','event_s')]:
            assert 0<=float(x[col])<=num[limit]
        margin=float(x['early_clearance_mm'])
        near(x['change_mm'],abs(1000*model.pad['compression_m']-float(x['stroke_max_mm'])-margin))
        if uid in trials:
            assert x['stop']==trials[uid]['stop']
            near(margin,1000*(model.pad['compression_m']-float(trials[uid]['max_s_m'])))
        if x['stop']:
            assert x['stop']=='compression' and x['outcome']=='censored' and x['passed']=='False'
            near(margin,0)
            assert 0<float(x['duration_s'])<1/model.freq
            assert max(float(x[k]) for k in ('stop_change_s','stop_shift_s'))<=num['event_s']
        else:
            assert x['outcome']=='complete' and x['passed']=='True'
            near(x['duration_s'],cfg['cycles']/model.freq)
            for k in ('repeat_m','repeat_m_s'):
                assert float(x[k])<=num[k]
            assert margin>float(x['change_mm'])
            if margin<1000*num['travel_m']:
                clearance(x)
        groups[i].append(x)
    for i in sorted(ends):
        print(i/100,'kg, compression stops',sum(bool(x['stop']) for x in groups[i]))
    assert not any(x['stop'] for x in groups[max(ends)])
    clearance(min(groups[max(ends)],key=lambda x:float(x['early_clearance_mm'])))
    print('Verified',len(trials),'search trials and',len(all_rows),'endpoint histories.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    verify(parser.parse_args().folder)
