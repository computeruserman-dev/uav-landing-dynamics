"""H033. Check the change of acceleration peak time near thrust extinction."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import thrust as t
from refine import calculate


def jobs():
    return [('touch',n/10,0,p) for n in (152,154,156,158) for p in t.phases]


def peaks(job):
    rows=[]
    for dt in t.steps[2:]:
        case=t.Landing(job,'C')
        hist,edges,_=t.window(case,dt,.04,10)
        points=hist+edges
        row=dict(run=t.tag(job,'C'),base_deg=job[-1],duration_ms=job[1],step_s=dt)
        for sign,name in [(-1,'before'),(1,'after')]:
            q=max((x for x in points if (x.t-case.end)*sign>=-1.e-13),key=lambda x:x.rhs[4])
            row[name+'_m_s2']=q.rhs[4]
            row[name+'_ms']=1000*(q.t-case.tc)
            row[name+'_N']=q.force
            row[name+'_thrust_N']=case.thrust(q.t,case.phase_at(q.t))
        rows.append(row)
    return rows


def run(folder,workers):
    t.preflight()
    out=folder/'crossover'
    out.mkdir(exist_ok=False,parents=True)
    results={key:[] for key in ('runs','refinement','events','transient')}
    targets=[('touch',d,0,p) for d in (14,15,16,17) for p in t.phases]+jobs()
    with TemporaryDirectory() as tmp:
        exe=t.build(tmp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for batch in pool.map(calculate,[(exe,j) for j in jobs()]):
                for rows,values in zip(results.values(),batch):
                    rows.extend(values)
            checks=[r for group in pool.map(peaks,targets) for r in group]
    for key,items in results.items():
        t.write_table(out/(key+'.csv'),items)
    t.write_table(out/'timing.csv',checks)
    print(len(jobs()),'pairs,',len(checks),'peak checks,',
          sum(not g['passed'] for g in results['refinement'] if g['final']),'unresolved')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
