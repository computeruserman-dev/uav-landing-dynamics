"""Local r refinement using the H028 driver, full event logic and horizon."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
from extend import (cfg, controls, digest, hardware, pairing, read, solve, write_table)


def main(folder,workers):
    params={}
    rows=read(folder/'summary.csv')
    for zeta in cfg['zeta']:
        group=sorted((r for r in rows if float(r['zeta'])==zeta),key=lambda r:float(r['r']))
        for left,right in zip(group,group[1:]):
            if left['complete']=='8' and right['censored']=='8':
                for i in range(round(100*float(left['r']))+1,round(100*float(right['r']))):
                    params[f'C{i:02d}D{round(100*zeta):02d}']=hardware(i/100,zeta)
    assert len(params)==12
    jobs=[(key,p,phase) for key,p in params.items() for phase in cfg['phase_deg']]
    out=folder/'refined'
    out.mkdir(exist_ok=False)
    refs=controls()
    pairs,grids,checks,events=[],[],[],[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for res in pool.map(solve,jobs):
            f=res['fields']
            pairs.append(pairing(res,params[f['mount']],refs))
            for x in res['rows']:
                grids.append(dict(**f,retained=x is res['rows'][-1],**x))
            for x in res['checks']:
                checks.append(dict(**f,final=x is res['checks'][-1],**x))
            events.extend(dict(**f,**e) for e in res['events'])
            if len(pairs)%8==0:
                print(f['mount'],Counter(x['outcome'] for x in pairs[-8:]),flush=True)
    for name,table in [('pairs',pairs),('runs',grids),('events',events),('refinement',checks)]:
        write_table(out/(name+'.csv'),table)
    meta=dict(source_sha256=digest(Path(__file__)),parent_inputs=digest(folder/'inputs.json'),
              parent_summary=digest(folder/'summary.csv'))
    (out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    main(args.folder,args.workers)
