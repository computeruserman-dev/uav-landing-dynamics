"""Paired exploratory samples using the external E03 worktree."""
import argparse
import instrument
import csv
import gzip
import hashlib
import io
import json
import math
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
cfg = json.loads((ROOT/'config/rail_sensitivity/design.json').read_text())
mounts = cfg['mounts']


def inputs(stream, i):
    rng = random.Random(f"{cfg['seed']}-{stream}-task-{i}")
    seed = random.Random(f"{cfg['seed']}-{stream}-rail-{i}").getrandbits(63)
    x = dict(task=f'{stream}_{i:04}',stream=stream,seed=seed,position=rng.uniform(25,750),
             phase=None,descent=1.5,mass=2.35,kg=2500,alpha=1/3,ramp=0,roll=0,pitch=0,
             factor='',level='')
    if stream=='mixed':
        x.update(descent=1.5*rng.uniform(.9,1.1),mass=2.35*rng.uniform(.8,1.2),
                 kg=2500*rng.uniform(.8,1.2),ramp=cfg['ramp_s'][i%3],
                 roll=math.radians(rng.uniform(-2,2)),pitch=math.radians(rng.uniform(-2,2)))
    if stream=='anchor' and i<4:
        x.update(phase=[0,225,270,315][i],seed=None,position=None)
    return x


def anchors(cross=None):
    for i in range(6):
        ref = inputs('anchor',i)
        if not cross:
            yield ref
        factors = cfg['factors']
        tests = [{f:v} for f,vs in factors.items() for v in vs] if not cross else [
            {cross[0]:x,cross[1]:y} for x in [min(factors[cross[0]]),max(factors[cross[0]])]
            for y in [min(factors[cross[1]]),max(factors[cross[1]])]]
        for j,test in enumerate(tests):
            name = 'joint' if cross else 'single'
            yield dict(ref,task=f'{name}_{i}_{j}',stream=name,factor='+'.join(test),
                       level='/'.join(map(str,test.values())),
                       **{k:math.radians(v) if k in ('roll','pitch') else v for k,v in test.items()})


def solve(x,dt,mount,trace=False):
    modes = rr.harmonic(x['phase']) if x['phase'] is not None else rr.track(x['seed'],10,x['position'])
    return rr.solve(exe,modes,mount,x['descent'],dt,horizon=cfg['horizon_s'],trace=trace,
                    **{k:x[k] for k in cfg['factors']})


def valid(a,b):
    if a[0]['status']==b[0]['status'] and a[0]['status'] in ('gear','up','down'):
        return abs(a[0]['stop_s']-b[0]['stop_s'])<=.0002 and max(
            a[0]['energy_error'],b[0]['energy_error'])<=.001 and event_match(a[1],b[1])
    return rr.gate(a,b)


def event_match(a,b):
    a,b = rr.groups(a),rr.groups(b)
    return len(a)==len(b) and all(s==r and abs(t-u)<=.0002 for (t,s),(u,r) in zip(a,b))


def eligible(r):
    return r['status']=='complete' and all((r[k]>=v if k.startswith('min') else r[k]<=v)
                                          for k,v in cfg['limits'].items())


def block(x):
    runs = []
    last = {}
    for dt in cfg['steps_s']:
        new = {k:solve(x,dt,k) for k in mounts}
        ok = {k:bool(last) and valid(last[k],new[k]) for k in mounts}
        for k,(r,ev,_) in new.items():
            if r['status']!='complete':
                for col in instrument.ANGLES:
                    r[col]=None
            runs.append(dict(task=x['task'],mount=k,dt_s=dt,gate=ok[k],events=json.dumps(ev,separators=(",",":")),**r))
        if all(ok.values()) or dt==cfg['steps_s'][-1]:
            break
        last = new
    pairs = []
    for k in mounts[1:]:
        b,c = new['B'][0],new[k][0]
        status = next((r['status'] for r in (b,c) if r['status']!='complete'),'complete')
        if not (ok[k] and ok['B']) and status not in ('prelimit','approach'):
            status='numerical'
        reduction = gain = old = fit = rank = None
        if status=='complete':
            gain = b['peak_N']-c['peak_N']
            reduction = 100*gain/b['peak_N']
            old = 100*(1-last[k][0]['peak_N']/last['B'][0]['peak_N'])
            rank = 'lower' if min(old,reduction)>.5 else 'higher' if max(old,reduction)<-.5 else 'undecided'
            fit = eligible(c)
        pairs.append(dict(task=x['task'],mount=k,dt_s=dt,status=status,gain_N=gain,
                          reduction_pct=reduction,previous_pct=old,rank=rank,eligible=fit,
                          tension=c['min_R_N']<0 if c['min_R_N'] is not None else None,
                          **{f'C_{f}':c[f] if gain is not None else None for f in
                             ('peak_N','leg_N','gear_mm','az_m_s2','min_R_N','max_R_N','max_mm','min_mm')}))
    return runs,pairs


def table(path,rows):
    with path.open('xb') as file:
        with gzip.GzipFile(filename='',fileobj=file,mode='wb',mtime=0,compresslevel=6) as gz:
            with io.TextIOWrapper(gz,newline='') as out:
                w=csv.DictWriter(out,rows[0],lineterminator='\n')
                w.writeheader()
                w.writerows(rows)


def select(pairs):
    ix={(p['task'],p['mount']):p for p in pairs}
    scores={}
    for x in anchors():
        if x['factor']:
            v=scores.setdefault(x['factor'],[0,0])
            for k in mounts[1:]:
                b=ix['anchor_000'+x['task'].split('_')[1],k]
                p=ix[x['task'],k]
                if None not in (p['eligible'],b['eligible']):
                    v[0]+=p['eligible']!=b['eligible']
                    v[1]=max(v[1],abs(p['C_peak_N']-b['C_peak_N']))
    return sorted(scores,key=lambda k:(-scores[k][0],-scores[k][1],k))[:2],scores


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--n',type=int,default=1000)
    ap.add_argument('--smoke',action='store_true')
    args=ap.parse_args()
    sys.path.insert(0,str(args.source.resolve()/'simulation/rail_random'))
    import random_rail as rr
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'solve'
        instrument.build(rr,exe)
        start=time.monotonic()
        if args.smoke:
            for i in range(10):
                print(solve(inputs('smoke',i),.00025,mounts[i%4])[0]['status'])
            print(time.monotonic()-start)
            sys.exit()
        out=args.out
        out.mkdir()
        allruns,allpairs,tasks=[],[],[]
        def collect(xs):
            tasks.extend(xs)
            for runs,pairs in pool.map(block,xs):
                allruns.extend(runs)
                allpairs.extend(pairs)
            print(len(tasks),len(allruns),time.monotonic()-start,flush=True)
        with ThreadPoolExecutor(4) as pool:
            collect(list(anchors()))
            cross,scores=select(allpairs)
            print(cross,scores,flush=True)
            collect(list(anchors(cross)))
            j=0
            for n in sorted(set([args.n]+[v for v in cfg['batches'] if v<args.n])):
                collect([inputs(s,i) for i in range(j,n) for s in ('fixed','mixed')])
                j=n
        table(out/'tasks.csv.gz',tasks)
        table(out/'runs.csv.gz',allruns)
        table(out/'pairs.csv.gz',allpairs)
        ix={x['task']:x for x in tasks}
        traces=[]
        for k in mounts[1:]:
            group=[p for p in allpairs if p['mount']==k and p['status']=='complete']
            for label,p in zip(("reference","force","stroke"),[group[0],max(group,key=lambda p:p["C_peak_N"]),
                      max(group,key=lambda p:p["C_max_mm"])]):
                for mount in ('B',k):
                    for r in solve(ix[p['task']],p['dt_s'],mount,True)[2]:
                        traces.append(dict(target=k,metric=label,task=p['task'],mount=mount,**r))
        for tag in ('gear','numerical'):
            p=next((p for p in allpairs if p['status']==tag),None)
            if p:
                for mount in ('B',p['mount']):
                    for r in solve(ix[p['task']],p['dt_s'],mount,True)[2]:
                        traces.append(dict(target=p['mount'],metric=tag,task=p['task'],mount=mount,**r))
        table(out/'trace.csv.gz',traces)
        hashes={p:digest(args.source/p) for p in ['simulation/rail_random/'+n for n in
                ('random_rail.py','landing.cpp')]+['config/rail_random/design.json',
                'config/rail_pilot/benchmark.json','docs/dynamics/check_carriers.py']}
        (out/'inputs.json').write_text(json.dumps(dict(source=hashes,scores=scores,cross=cross,
            solver_commit='e7fc1b7c3432d6eae9d0775a171848b8f447caed',
            instrument=digest(Path(instrument.__file__)),python=sys.version.split()[0],design=cfg,script=digest(Path(__file__)),n=args.n),indent=2)+'\n')
