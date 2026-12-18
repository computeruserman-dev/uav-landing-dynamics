"""H033. Refine touch-triggered ramp durations between 5 and 20 ms."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import thrust as t
sys.path.insert(0,str(t.ROOT/'docs/research/rail_thrust'))
from check_transient import check


def jobs():
    return [('touch',d,0,p) for d in range(5,21) if d not in t.cfg['ramp_ms'] for p in t.phases]


def calculate(arg):
    exe,job=arg
    r,g,e,_=t.solve((exe,job))
    return r,g,e,check(job)


def run(folder,workers):
    t.preflight()
    out=folder/'refined'
    out.mkdir(exist_ok=False,parents=True)
    results={key:[] for key in ('runs','refinement','events','transient')}
    assert len(jobs())==104 and not set(jobs()).intersection(t.jobs())
    with TemporaryDirectory() as tmp:
        exe=t.build(tmp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for i,case in enumerate(pool.map(calculate,[(exe,j) for j in jobs()]),1):
                for batch,rows in zip(results.values(),case):
                    batch.extend(rows)
                if i%8==0:
                    print(i,jobs()[i-1][1],'ms',sum(not g['passed'] for g in results['refinement'] if g['final']),
                          'final failures',flush=True)
    for stem,batch in results.items():
        t.write_table(out/(stem+'.csv'),batch)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
