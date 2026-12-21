"""Run one stage. Physical attempts are content-addressed and checkpointed atomically."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import os
import subprocess
import time
import zlib
from design import *
from compare import issues,paired,steady

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def fingerprint():
    files=[*CONF.glob('*.json'),HERE/'engine.cpp',HERE/'design.py',HERE/'compare.py',HERE/'run.py',
           ROOT/G['pilot'],ROOT/G['ship'],ROOT/'docs/dynamics/check_carriers.py']
    return dict(files={str(p.relative_to(ROOT)):sha(p) for p in sorted(files)},
                clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
                flags=G['flags'],python=sys.version.split()[0])

def write_csv(path,rows):
    with path.open('x',newline='') as f:
        writer=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def init(work):
    work.mkdir(parents=True,exist_ok=True)
    pin=work/'inputs.json'
    if pin.exists():
        if read(pin)!=fingerprint():
            raise ValueError('Inputs changed. Use a fresh directory.')
    else:
        pin.write_text(json.dumps(fingerprint(),indent=2)+'\n')
        write_csv(work/'plan.csv',plan())
        for i in range(256):
            (work/'cache'/('%02x'%i)).mkdir(parents=True)
    exe=work/'integrate'
    if not exe.exists():
        subprocess.run(['clang++',*G['flags'],str(HERE/'engine.cpp'),'-o',exe],check=True)
        (work/'binary.sha').write_text(sha(exe))
    assert sha(exe)==(work/'binary.sha').read_text()

def path_for(work,aid):
    return work/'cache'/aid[:2]/aid

def load_raw(work,aid):
    buf=path_for(work,aid).read_bytes()
    raw=zlib.decompress(buf[32:])
    assert hashlib.sha256(raw).digest()==buf[:32]
    d=json.loads(raw)
    assert d['id']==aid
    return d

def attempt(work,runs,levels,duration,steps):
    data={}
    needs={}
    for i in levels:
        for a in runs:
            uid=a['run_id']
            aid=key([uid,a['args'],steps[i],duration])
            path=path_for(work,aid)
            if path.exists():
                data[uid,i]=load_raw(work,aid)
            else:
                needs[aid]=(uid,i,[aid,steps[i],duration,*a['args'],'-'])
    if needs:
        lines=''.join(' '.join(map(str,v[2]))+'\n' for v in needs.values())
        output=subprocess.run([work/'integrate'],input=lines.encode(),stdout=subprocess.PIPE,check=True).stdout.splitlines()
        assert len(output)==len(needs)
        for raw,(aid,(uid,i,_)) in zip(output,needs.items()):
            d=json.loads(raw)
            assert d['id']==aid
            path=path_for(work,aid)
            tmp=path.with_suffix('.%s'%os.getpid())
            tmp.write_bytes(hashlib.sha256(raw).digest()+zlib.compress(raw,1))
            tmp.replace(path)
            data[uid,i]=d
    return data

def batch(params):
    work,rows,minimum,window=params
    duration,steps=clock(rows[0]['base'])
    if window:
        duration=window
    if rows[0]['base'].startswith('vessel'):
        minimum=max(minimum,2)
    r=approach(rows[0],'r')
    runs=[r]+[approach(row,'p') for row in rows]
    assert len(set(a['run_id'] for a in runs))==len(runs)
    for row,p in zip(rows,runs[1:]):
        validate(row,r)
        validate(row,p)
        assert r['monotone'] and p['monotone'], 'Nonmonotone approach requires diagnosis'
    history=[]
    for repeat in range(2):
        data=attempt(work,runs,range(minimum+1),duration,steps)
        for i in range(minimum,len(steps)):
            if i>minimum:
                data.update(attempt(work,runs,[i],duration,steps))
            def both(j):
                return [data[x['run_id'],k] for k in (j-1,j) for x in (r,p)]
            retry=False
            tail=False
            for row,p in zip(rows,runs[1:]):
                for j in range(1 if i==minimum else i,i+1):
                    ab=both(j)
                    errs=issues(*ab)
                    history.append([row['pair_id'],duration,j,*[x['id'] for x in ab],'|'.join(errs)])
                retry |= bool(errs)
                tail |= not all(steady(x) for x in ab)
            if not retry or tail:
                break
        if not tail or repeat:
            break
        duration*=2
    results=[]
    for row,p in zip(rows,runs[1:]):
        results.append(dict(row,window=duration,level=i,dt=steps[i],**paired(*both(i))))
    return results,history

def group(rows):
    groups=defaultdict(list)
    for row in rows:
        groups[row['arrival_id']].append(row)
    return list(groups.values())

def stage(work,name,rows,workers,minimum=1,window=None):
    dest=work/(name+'.jsonl')
    desc=key([rows,minimum,window,sha(work/'inputs.json')])
    stamp=work/(name+'.sha')
    if dest.exists():
        assert stamp.read_text()==desc+' '+sha(dest)
        return list(iter_stage(work,name))
    temp=dest.with_suffix('.part')
    grouped=group(rows)
    total=len(grouped)
    start=time.monotonic()
    out=[]
    with temp.open('w') as f, ProcessPoolExecutor(max_workers=workers) as pool:
        args=((work,block,minimum,window) for block in grouped)
        for n,(result,history) in enumerate(pool.map(batch,args,chunksize=2),1):
            f.write(json.dumps([result,history],separators=(',',':'),allow_nan=False)+'\n')
            out.extend(result)
            if n%200==0 or n==total:
                print(name,n,total,round(time.monotonic()-start,2),Counter(r['status'] for r in out),flush=True)
    stamp.write_text(desc+' '+sha(temp))
    temp.replace(dest)
    return out

def iter_stage(work,name):
    path=work/(name+'.jsonl')
    with path.open() as f:
        for line in f:
            yield from json.loads(line)[0]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['plan','anchors','pilot','grid','refine','controls'])
    ap.add_argument('work',type=Path)
    ap.add_argument('--workers',type=int,default=6)
    ap.add_argument('--resume',action='store_true')
    args=ap.parse_args()
    w=args.work.resolve()
    if w.exists() and (w/'inputs.json').exists() and args.action=='plan' and not args.resume:
        raise FileExistsError(w)
    init(w)
    n=args.workers
    if args.action in ('anchors','pilot'):
        rows=list(anchors() if args.action=='anchors' else pilot())
        out=stage(w,args.action,rows,n,2)
        assert all(x['status']=='complete' for x in out)
        for x in out:
            print(x['label'],*[x[k] for k in ('r_Q','p_Q','r_P','p_P','G1','G','p_peak_cycle','p_returns')])
    elif args.action=='grid':
        for name in ['anchors','pilot']:
            assert all(x['status']=='complete' for x in iter_stage(w,name))
        rows=list(regular())
        for count,name in [(1,'first'),(4,'four'),(12,'regular')]:
            stage(w,name,[r for r in rows if r['mount'] in MOUNTS[:count]],n)
        stage(w,'probe',list(regular(True)),n)
    elif args.action=='refine':
        import refine
        refine.run(w,n)
    elif args.action=='controls':
        import controls
        controls.run(w,n)

if __name__=='__main__':
    main()
