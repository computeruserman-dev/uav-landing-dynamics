"""H032. Supplemental amplitude samples and the shortest rigid flights."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import check_transient as fine
from check_transient import roll,m,metrics,Landing,tag,cfg,read,write_table


def jobs():
    return [(315,amp,f,psi) for amp in (.45,.46,.47,.48) for f in cfg['roll_Hz'] for psi in (0,180)]


def shortest(exe,folder):
    source=folder/'supplement'
    rows=sorted((r for r in read(source/'runs.csv') if r['kind']=='B' and r['retained']=='True'),
                key=lambda r:float(r['min_flight_s']))
    events=read(source/'events.csv')
    records=[]
    for r in rows[:2]:
        name=r['run']
        expected=[dict(foot=int(e['foot']),event=e['event'],elapsed_s=float(e['elapsed_s']))
                  for e in events if e['run']==name]
        case=Landing('B',(int(r['base_deg']),float(r['roll_mrad']),float(r['roll_Hz']),int(r['roll_deg'])))
        assert name==tag(case.job,'B')
        for dt in (roll.steps[-1]/2,roll.steps[-1]/4):
            hist,_,initial=roll.integrate(exe,case,dt,cfg['periods'],depth=10)
            ev,flights,issues=metrics.crossings(case,hist,initial)
            assert not issues and len(flights)==int(r['recontacts'])
            assert [p for _,p in metrics.sequence(ev)]==[p for _,p in metrics.sequence(expected)]
            start,end=min(flights,key=lambda p:p[1]-p[0])
            t=.5*(start+end)
            i=int(t/dt)
            point=m.interpolate(case,hist[i],hist[i+1],t/dt-i)
            assert min(point.gaps)>roll.num['open_m']
            records.append(dict(run=name,step_s=dt,flights=len(flights),start_s=start,
                                end_s=end,duration_us=1e6*(end-start),mid_min_gap_um=1e6*min(point.gaps)))
    return records


def run(folder,workers):
    out=folder/'local'
    out.mkdir()
    with TemporaryDirectory() as tmp:
        exe=roll.build(tmp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows,checks,events=[],[],[]
            for r,c,e in pool.map(roll.solve,[(exe,j) for j in jobs()]):
                rows.extend(r)
                checks.extend(c)
                events.extend(e)
            for key,records in [('runs',rows),('refinement',checks),('events',events)]:
                write_table(out/(key+'.csv'),records)
            print('Full local histories',sum(x['retained'] for x in rows),
                  'failed comparisons',sum(not c['passed'] for c in checks),flush=True)
            results=pool.map(fine.check,[(exe,j,k) for j in jobs() for k in 'BC'])
            write_table(out/'transient.csv',[row for records in results for row in records])
        write_table(out/'shortest.csv',shortest(exe,folder))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
