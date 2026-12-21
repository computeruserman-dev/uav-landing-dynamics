"""Lossless, deterministic solver export. Shard only between attempts."""
import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import zlib
from design import approach, clock, key, ROOT
from run import path_for, sha, fingerprint

EVENTS='attempt_id time_s before after lo_s hi_s g1 g2 q1 q2'
CYCLES='attempt_id ep no start end peak_N peak_s crest_mm crest_s trough mask_peak N1 N2 g1 g2 q1 q2 closed'
CHECKS='study pair_id window level r_previous p_previous r_id p_id reason'

class Archive:
    def __init__(self,root,name,fields=None,limit=38000000):
        self.root=root
        self.name=name
        self.n=0
        self.f=None
        self.fields=fields
        self.limit=limit
        self.count=0

    def begin(self,keys=None):
        if self.f and self.f.tell()<self.limit:
            return
        if self.f:
            self.z.close()
            self.f.close()
        self.n+=1
        self.path=self.root/('%s.%03d.csv.gz'%(self.name,self.n))
        self.f=self.path.open('xb')
        self.z=gzip.GzipFile(filename='',fileobj=self.f,mode='wb',mtime=0,compresslevel=5)
        if self.fields is None:
            self.fields=list(keys)
        self.z.write((','.join(self.fields)+'\n').encode())

    def mapping(self,d):
        self.begin(d)
        # These columns are scalars and identifiers without commas.
        assert set(d).issubset(self.fields)
        line=','.join('' if d.get(k) is None else str(d[k]) for k in self.fields)
        assert line.count(',')+1==len(self.fields) and '\n' not in line
        self.z.write((line+'\n').encode())
        self.count+=1

    def vectors(self,aid,raw):
        self.begin()
        assert raw.startswith(b'[[') and raw.endswith(b']]')
        prefix=aid.encode()+b','
        self.z.write(prefix+raw[2:-2].replace(b'],[',b'\n'+prefix)+b'\n')
        self.count+=raw.count(b'],[')+1

    def finish(self):
        self.z.close()
        self.f.close()
        if self.n==1:
            self.path.rename(self.root/(self.name+'.csv.gz'))
        print(self.name,self.count,'rows in',self.n,'files',flush=True)

def sources(work,stages):
    for stage in stages:
        p=work/(stage+'.jsonl')
        assert sha(p)==(work/(stage+'.sha')).read_text().split()[1]
        with p.open() as f:
            for line in f:
                rec,hist=json.loads(line)
                yield stage,rec,hist

def read_token(work,aid):
    data=path_for(work,aid).read_bytes()
    raw=zlib.decompress(data[32:])
    assert hashlib.sha256(raw).digest()==data[:32]
    data,details=raw.split(b',"events":')
    ev,cy=details[:-1].split(b',"cycles":')
    values=json.loads(data+b'}')
    assert values.pop('id')==aid
    return values,ev,cy

def annotations(records,stage):
    """Compare peak and feasible choices only on common complete sets."""
    state='not_applicable'
    if stage in ('regular','probe'):
        assert len(records)==12 and len({r['r_id'] for r in records})==1
        state='insufficient'
        if all(x['status']=='complete' for x in records):
            sort=sorted(records,key=lambda r:(r['p_P'],r['mount']))
            valid=[r for r in sort if r['eligible']]
            state='empty' if not valid else 'same' if valid[0]==sort[0] else 'changed'
    for r in records:
        r['selection_change']=state
        r['eligibility']=('withheld' if r['status']!='complete' or r['change']=='replay' else
                          'pass' if r['eligible'] else 'fail')

def export(work,dest,stages):
    assert fingerprint()==json.loads((work/'inputs.json').read_text())
    assert not dest.exists()
    dest.mkdir(parents=True)
    shutil.copyfile(work/'plan.csv',dest/'plan.csv')
    cols={'study':None,'selection_change':None,'eligibility':None}
    finals=set()
    for study,records,hist in sources(work,stages):
        for r in records:
            cols.update(r)
            finals.update((r['r_id'],r['p_id']))
    for k in ('study','status','reason','pair_id','arrival_id','base','mount','V','ms','phase',
              'r_stop','p_stop','level','window','r_id','p_id'):
        assert k in cols
    pairs=Archive(dest,'pairs',list(cols),90000000)
    runs=Archive(dest,'runs')
    events=Archive(dest,'events',EVENTS.split())
    cycles=Archive(dest,'cycles',CYCLES.split())
    checks=Archive(dest,'convergence',CHECKS.split())
    seen=set()
    attempted=set()
    last=None
    counts=defaultdict(int)
    out=(dest/'exclusions.csv').open('x')
    exclusions=csv.DictWriter(out,('study status reason pair_id arrival_id base mount V ms phase '
                                  'r_stop p_stop level window r_id p_id').split(),extrasaction='ignore',lineterminator='\n')
    exclusions.writeheader()
    for study,records,hist in sources(work,stages):
        if study!=last:
            print(study,len(seen),'attempts already archived',flush=True)
            last=study
        annotations(records,study)
        rows={x['pair_id']:x for x in records}
        lookup={}
        for r in records:
            r['study']=study
            pairs.mapping(r)
            counts[study]+=1
            if r['status']!='complete':
                exclusions.writerow(r)
        for items in hist:
            c=dict(zip(CHECKS.split(),[study]+items))
            checks.mapping(c)
            r=rows[c['pair_id']]
            steps=clock(r['base'])[1]
            for side in ('r','p'):
                for suffix,offset in (('_previous',1),('_id',0)):
                    aid=c[side+suffix]
                    if aid in seen:
                        continue
                    seen.add(aid)
                    dt=steps[c['level']-offset]
                    uid=side,r['pair_id'] if side=='p' else r['arrival_id']
                    if uid not in lookup:
                        lookup[uid]=approach(r,side)
                    meta=lookup[uid].copy()
                    assert key([meta['run_id'],meta.pop('args'),dt,c['window']])==aid
                    d,ev,cy=read_token(work,aid)
                    if aid in finals:
                        cycles.vectors(aid,cy)
                    events.vectors(aid,ev)
                    runs.mapping(dict(attempt_id=aid,**meta,dt=dt,window=c['window'],**d,
                                      episode_censored=d['release_s'] is None))
                    attempted.add(meta['run_id'])
    out.close()
    assert finals<=seen
    for arc in (runs,events,cycles,checks,pairs):
        arc.finish()
    if len(stages)>2:
        assert len(seen)==sum(1 for d in (work/'cache').iterdir() for f in d.iterdir() if not f.suffix)
        shutil.copytree(work/'extra',dest,dirs_exist_ok=True)
    meta=dict(inputs=fingerprint(),stages=counts,physical_histories=len(attempted),
              attempts=len(seen),retained_attempts=len(finals),events=events.count,
              cycles=cycles.count,comparisons=checks.count,
              memberships=pairs.count,plan_sha256=sha(dest/'plan.csv'))
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')

def stages(w):
    names=['anchors','pilot','first','four','regular','probe','local','midpoint',
           'heave_slice','interior']
    names.extend(sorted(p.stem for p in w.glob('boundary*.jsonl')))
    return names+['holdout','controls','common']

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--pilot',action='store_true')
    opts=parser.parse_args()
    export(opts.work,opts.dest,['anchors','pilot'] if opts.pilot else stages(opts.work))
