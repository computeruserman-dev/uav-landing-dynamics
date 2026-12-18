"""H029. Check the short full separation and bracket selected reaction sign changes."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from early import check
from sweep import batch, cfg, compute, extend, model, num, preflight, read, speed_binding, tag, write_table


def repeat_pair(out,params):
    records=[]
    v,d=1.5,270
    for key in ('B','C25D10'):
        previous=None
        with speed_binding(v),batch.bound_mount(params[key],d) as case:
            for dt in (num['fine_s'],num['extra_s'],num['extra_s']/2):
                row,events,_=extend.grid(case,dt,cfg['cycles'],False)
                assert row['status']=='resolved'
                if previous:
                    gate=extend.compare(previous,(row,events))
                    assert gate['outcome']=='complete'
                previous=(row,events)
                active=set()
                gaps=[]
                for e in events:
                    if e['event']=='strike':
                        if not active and e['elapsed_s']>0:
                            gaps.append((start,e['elapsed_s']))
                        active.add(e['foot'])
                    else:
                        active.remove(e['foot'])
                        if not active:
                            start=e['elapsed_s']
                assert len(gaps)==row['recontacts']
                a,b=min(gaps,key=lambda x:x[1]-x[0])
                records.append(dict(run=tag(v,key,d),step_s=dt,recontacts=len(gaps),
                    shortest_open_s=b-a,release_s=a,return_s=b,peak_N=row['peak_N'],
                    max_stroke_m=row['stroke_max_m'],energy_error=row['energy_error'],
                    repeat_m=row['repeat_m'],repeat_m_s=row['repeat_m_s'],
                    change_event_s=gate['event_change_s'] if dt!=num['fine_s'] else None))
    for i in range(3):
        records[i+3]['eta_whole']=records[i+3]['peak_N']/records[i]['peak_N']
        records[i]['eta_whole']=None
    write_table(out/'short_flight.csv',records)


def locate(job):
    key,p,d,left,right=job
    assert left['negative_R']=='False' and right['negative_R']=='True'
    lo,hi=[round(float(r['speed_m_s'])*100) for r in (left,right)]
    history=[]
    while hi-lo>1:
        mid=(lo+hi)//2
        row=check((mid/100,key,p,d))
        assert not row['stop']
        history.append(row)
        if row['min_R_N']<0:
            hi=mid
        else:
            lo=mid
    return history,[(v/100,key,p,d) for v in (lo,hi)]


def verify(job):
    v,k,p,d=job
    result=compute(job)
    a,b=result['rows'][-2:]
    gate=result['checks'][-1]
    quick=check(job)
    x,y,z=a['min_mount_N'],b['min_mount_N'],quick['min_R_N']
    shift=max(abs(x-y),abs(y-z))
    valid=(gate['outcome']=='complete' and not quick['stop'] and
           len({x<0,y<0,z<0})==1 and abs(y)>shift)
    return dict(run=tag(v,k,d),mount=k,phase_deg=d,speed_m_s=v,verified=valid,
                min_R_N=y,previous_R_N=x,early_R_N=z,R_change_N=shift,
                time_R_s=quick['time_R_s'],energy_error=b['energy_error'],
                repeat_m=b['repeat_m'],repeat_m_s=b['repeat_m_s'],**gate)


def run(folder,workers):
    params=preflight()
    pairs=read(folder/'pairs.csv')
    jobs=[]
    for k,p in params.items():
        if k=='B':
            continue
        for d in cfg['phase_deg']:
            group=sorted([r for r in pairs if r['mount']==k and int(r['phase_deg'])==d],
                         key=lambda r:float(r['speed_m_s']))
            assert len(group)==3 and all(x['outcome']=='complete' and x['R_sign_agrees']=='True' for x in group)
            for a,b in zip(group,group[1:]):
                if a['negative_R']!=b['negative_R']:
                    jobs.append((k,p,d,a,b))
    assert len(jobs)==32
    with ProcessPoolExecutor(max_workers=workers) as pool:
        repeat=pool.submit(repeat_pair,folder,params)
        history,endpoints=[],[]
        for intermediate,last in pool.map(locate,jobs):
            history.extend(intermediate)
            endpoints.extend(last)
        write_table(folder/'search.csv',history)
        print(len(history),'short-window trials.',flush=True)
        verified=list(pool.map(verify,endpoints))
        repeat.result()
    write_table(folder/'brackets.csv',verified)
    print(sum(r['verified'] for r in verified),'verified endpoints of',len(verified))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
