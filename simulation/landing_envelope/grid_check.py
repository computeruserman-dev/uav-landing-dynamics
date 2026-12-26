"""Compare the second-grid decisions to accepted regular and probe classifications."""
import csv
from collections import Counter
from pathlib import Path
import argparse

from design import BASES,MOUNTS
from run import iter_stage,group,load_raw,write_csv
from compare import paired

def audit(work):
    result=[]
    for study,n in [('regular',47040),('probe',1920)]:
        rows=list(iter_stage(work,study))
        assert len(rows)==len({x['pair_id'] for x in rows})==n
        for block in group(rows):
            assert len({x['r_id'] for x in block})==1 and set(x['mount'] for x in block)==set(MOUNTS)
        labels={x['pair_id']:x for x in rows}
        summary={b:Counter() for b in BASES}
        import json
        with (work/(study+'.jsonl')).open() as f:
            for line in f:
                records,history=json.loads(line)
                for pid,window,level,r,p,R,P,reason in history:
                    if level!=1:
                        continue
                    x=labels[pid]
                    s=summary[x['base']]
                    s['pairs']+=1
                    s['complete']+=x['status']=='complete'
                    s['first_grid_failures']+=bool(reason)
                    if x['status']=='complete':
                        s['reversals']+=x['comparison']=='first_to_full_reversal'
                        s['after_separation']+=x['comparison']=='first_to_full_reversal' and x['p_peak_episode']>1
                    if x['level']==1 or reason or x['status']!='complete':
                        continue
                    y=paired(*[load_raw(work,id_) for id_ in (r,p,R,P)])
                    assert y['status']=='complete'
                    s['both_valid_refined']+=1
                    for k in ('G1_class','G_class','peak_origin','eligible','relaxed','p_returns','r_returns','cycle_sensitive'):
                        s[k+'_changed']+=x[k]!=y[k]
                    for k in ('p_P','r_P','G','G1'):
                        s[k+'_max_shift']=max(s[k+'_max_shift'],abs(x[k]-y[k]))
        for b,s in summary.items():
            if s:
                result.append(dict(study=study,base=b,**s))
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work',type=Path)
    ap.add_argument('dest',type=Path)
    o=ap.parse_args()
    write_csv(o.dest,audit(o.work))
