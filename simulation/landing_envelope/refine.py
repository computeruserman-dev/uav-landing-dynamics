"""R4. Adjacent regular transitions, fixed slices and sealed cross-checks."""
import json
import hashlib
from collections import Counter,defaultdict
from design import A,D,BASES,record,modify,matrix
from run import iter_stage,stage,sha,write_csv

AXES={'phase':.25,'V':.005,'ms':2}

def edges(rows,axis,circular=False):
    groups=defaultdict(list)
    keys=['base','mount']+[k for k in AXES if k!=axis]
    for row in rows:
        if row[axis] is not None:
            groups[tuple(row[k] for k in keys)].append(row)
    for group in groups.values():
        group.sort(key=lambda r:r[axis])
        yield from zip(group,group[1:])
        if circular and len(group)>1:
            yield group[-1],group[0]

def span(a,b,axis):
    return b[axis]-a[axis]+(360 if axis=='phase' and b[axis]<a[axis] else 0)

def trigger(a,b):
    changed=[key for key in ['status','r_stop','p_stop','r_peak_episode','p_peak_episode','r_peak_cycle',
              'p_peak_cycle','peak_origin','G_class','G1_class','eligible','r_ok','p_ok','relaxed']
             if a.get(key)!=b.get(key)]
    if a['status']==b['status']=='complete':
        for key in ('G','G1','p_R_min'):
            sign=lambda x: 0 if not x else 1 if x>0 else -1
            if sign(a[key])!=sign(b[key]):
                changed.append('sign_'+key)
        if any(v[k] == 'within_band' for v in (a,b) for k in ('G_class','G1_class')):
            changed.append('band')
        for s in (15,20,30):
            if (a['p_s_max_mm']<=s)!=(b['p_s_max_mm']<=s):
                changed.append('stroke_%s'%s)
    return '|'.join(changed)

def midpoint(a,b,axis):
    value=a[axis]+span(a,b,axis)/2
    return modify(a,**{axis:round(value%360 if axis=='phase' else value,10)})

def round_one(regular):
    for axis in AXES:
        for a,b in edges(regular,axis,axis=='phase'):
            cause=trigger(a,b)
            if cause:
                r=midpoint(a,b,axis)
                yield dict(r,axis=axis,left=a['pair_id'],right=b['pair_id'],trigger=cause)

def selected(a,axis):
    # Fixed low-speed slices through the reference mount and phase.
    # Add absolute and relative extremes separately outside these slices.
    if a['mount']!='C25D10':
        return False
    return ((axis=='V' or a['V'] in (.05,.1)) and (axis=='ms' or a['ms']==80)
            and (axis=='phase' or a['phase'] in (None,90,91.5)))

def decision(a):
    return tuple(a.get(k) for k in ['status','G1_class','G_class','eligible','r_ok','p_ok','peak_origin'])

def brackets(archive,important):
    for axis in AXES:
        for a,b in edges(archive,axis,axis=='phase'):
            if a['base']=='heave':
                continue
            if not (selected(a,axis) or a['pair_id'] in important or b['pair_id'] in important):
                continue
            if decision(a)!=decision(b) and a['status']==b['status']=='complete':
                yield axis,a,b

def store(path,value):
    if path.exists():
        assert path.read_text()==value
    else:
        path.write_text(value)

def run(w,n):
    regular=list(iter_stage(w,'regular'))
    assert len(regular)==47040 and sum(1 for _ in iter_stage(w,'probe'))==1920
    extra=w/'extra'/'tables'
    extra.mkdir(exist_ok=True,parents=True)
    local=list(matrix(BASES,A['local_V'],A['local_ms'],A['local_deg'],['C25D10']))
    assert len(local)==945
    localrows=stage(w,'local',local,n,2)
    mids=list(round_one(regular))
    assert len(mids)==len({x['pair_id'] for x in mids})
    print('First refinement',Counter((r['axis'],r['base']) for r in mids),flush=True)
    midrows=stage(w,'midpoint',mids,n)
    heave=[record('heave',1,0,p/20,'C25D10') for p in range(1800,1861)]
    stage(w,'heave_slice',heave,n,3)
    # Recheck all four corners and a strict interior point of a fixed rectangle.
    inside=list(matrix(BASES,[.05,.0525,.055],[80,82.5,85],[91.5],['C25D10']))
    stage(w,'interior',inside,n,3)
    important=set()
    for base in BASES:
        subset=[x for x in regular if x['base']==base and x['status']=='complete']
        for score in (lambda x:x['G'],lambda x:-x['delta_N']):
            for eligible in (True,False):
                for rev in (True,False):
                    candidates=[r for r in subset if r['eligible']==eligible and
                                (not rev or r['comparison']=='first_to_full_reversal')]
                    if candidates:
                        important.add(min(candidates,key=lambda r:(score(r),r['pair_id']))['pair_id'])
    # Include screen changes on the 1 and 1.5 m/s reference ray as well.
    important.update(x['pair_id'] for x in regular if x['mount'] in ('C25D10','C25D25','C20D10','C20D50')
                     and x['V'] in (1,1.5) and x['ms']==0 and x['phase'] in (None,0))
    index={x['pair_id']:x for x in regular+midrows+list(iter_stage(w,'probe'))+localrows}
    tasks=list(brackets(index.values(),important))
    del index
    result=[]
    for depth in range(7):
        requested={}
        todo=[]
        for axis,a,b in tasks:
            width=span(a,b,axis)
            if width<=AXES[axis]+1e-10 or depth==6:
                result.append(dict(axis=axis,base=a['base'],mount=a['mount'],V=a['V'],ms=a['ms'],phase=a['phase'],
                       lower=a[axis],upper=b[axis],width=width,left=a['pair_id'],right=b['pair_id'],
                       left_G=a['G'],right_G=b['G'],left_G1=a['G1'],right_G1=b['G1'],
                       left_pass=a['eligible'],right_pass=b['eligible'],trigger=trigger(a,b),
                       met=width<=AXES[axis]+1e-10))
            else:
                r=midpoint(a,b,axis)
                requested[r['pair_id']]=dict(r,axis=axis,left=a['pair_id'],right=b['pair_id'])
                todo.append((axis,a,b,r['pair_id']))
        if not requested:
            break
        fresh=stage(w,'boundary%d'%depth,list(requested.values()),n,3)
        byid={r['pair_id']:r for r in fresh}
        tasks=[]
        for axis,a,b,pid in todo:
            c=byid[pid]
            if c['status']=='complete':
                tasks.extend((axis,x,y) for x,y in ((a,c),(c,b)) if decision(x)!=decision(y))
    if not (extra/'brackets.csv').exists():
        write_csv(extra/'brackets.csv',result)
    # Do not read the withheld set until the tested grid and contrasts are frozen.
    frozen={p.stem:sha(p) for p in sorted(w.glob('*.jsonl'))
            if p.stem not in ('holdout','controls','common')}
    frozen['refine_source']=sha(__import__('pathlib').Path(__file__))
    frozen['prediction']='Use the nearest regular speed, decay and circular phase, breaking ties toward smaller coordinates. Compare joint directions and eligibility.'
    frozen['regular_counts']=dict(Counter(x.get('comparison',x['status']) for x in regular))
    frozen['rectangles']='Prespecified 0.050–0.055 m/s and 80–85 ms at 91.5 degrees or at rest'
    store(extra/'freeze.json',json.dumps(frozen,sort_keys=True,indent=2)+'\n')
    held=list(matrix(BASES,A['withheld_V'],A['withheld_ms'],A['withheld_deg'],A['withheld_mounts']))
    assert len(held)==198
    seen={x['pair_id'] for name in frozen if (w/(name+'.jsonl')).exists() for x in iter_stage(w,name)}
    stage(w,'holdout',[dict(r,reused=r['pair_id'] in seen) for r in held],n,2)
