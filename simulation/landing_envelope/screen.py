"""Independent application of example engineering limits to exported pairs."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import io
from pathlib import Path
from statistics import median
from itertools import product

from design import BASES, D, MOUNTS
from run import write_csv

def stream(folder):
    with gzip.open(folder/'pairs.csv.gz','rt') as f:
        for x in csv.DictReader(f):
            if x['study'] in ('first','four'):
                continue
            for k in ('phase','V','ms','mass','G','G1','delta_N','r_P','p_P','r_Q','p_Q','r_az','p_az',
                      'p_leg_N','p_pitch_load_Nm','p_leg_mm','r_leg_mm','p_R_min','p_s_max_mm','p_s_min_mm',
                      'r_P_drift','p_P_drift','r_leg_mm_drift','p_leg_mm_drift','p_s_max_mm_drift','p_R_min_drift'):
                x[k]=float(x[k]) if x[k] else None
            yield x

def evaluate(x):
    out={k:x[k] for k in ['study','pair_id','arrival_id','base','mount','V','ms','phase','status',
                           'comparison','peak_origin','selection_change','delta_N','G1','G']}
    if x['status']!='complete' or x['change']=='replay':
        out['eligibility']='withheld'
        return out
    g=9.81*x['mass']
    for s in 'rp':
        out[s+'_margin_N']=200-x[s+'_P']
        out[s+'_margin_mm']=20-x[s+'_leg_mm']
        out[s+'_weight_ratio']=x[s+'_P']/g
        out[s+'_force_change_N']=x[s+'_P_drift']
        out[s+'_leg_change_mm']=x[s+'_leg_mm_drift']
    for unit in ('N','mm'):
        r=out['r_margin_'+unit]
        p=out['p_margin_'+unit]
        out['common_'+unit]=('both_fail' if r<0 else 'new_fail') if p<0 else ('rigid_only_fail' if r<0 else 'both_pass')
    rigid=min(out['r_margin_N'],out['r_margin_mm'])>=0
    guide=min(out['p_margin_N'],out['p_margin_mm'])>=0
    out.update(rigid_ok=rigid,passive_common_ok=guide,
               downward_margin_mm=25-x['p_s_max_mm'],upward_margin_mm=20+x['p_s_min_mm'],
               signed_reaction_N=x['p_R_min'],tension_N=max(0,-x['p_R_min']),
               reaction_change_N=x['p_R_min_drift'],travel_change_mm=x['p_s_max_mm_drift'],
               rigid_az_m_s2=x['r_az'],passive_az_m_s2=x['p_az'],passive_foot_N=x['p_leg_N'],
               pitch_contact_moment_Nm=x['p_pitch_load_Nm'])
    for s in (15,20,25,30):
        ok=guide and x['p_s_max_mm']<=s and out['upward_margin_mm']>=0
        out['relaxed_'+str(s)]=ok
        out['nonnegative_'+str(s)]=ok and x['p_R_min']>=0
    out['eligibility']='pass' if out['nonnegative_25'] else 'fail'
    assert str(out['nonnegative_25'])==x['eligible'] and str(out['relaxed_25'])==x['relaxed']
    return out

def selection(group,condition):
    assert len(group)==12 and {d['mount'] for d in group}==set(MOUNTS)
    row={k:group[0][k] for k in ['study','arrival_id','base','V','ms','phase']}
    good=[x for x in group if x['status']=='complete']
    assert len({x['r_id'] for x in group})==1
    eligible=[x for x in good if x[condition]=='True']
    def best(options,key):
        if options:
            return min(options,key=lambda x:(x[key],x['mount']))['mount']
        return ''
    whole=best(good,'p_P')
    cycle=best(good,'p_Q')
    qualified=best(eligible,'p_P')
    qcycle=best(eligible,'p_Q')
    status='insufficient' if len(good)!=12 else 'empty' if not eligible else 'changed' if whole!=qualified else 'same'
    if condition=='eligible':
        assert all(d['selection_change']==status for d in group)
    row.update(rule=condition,complete=len(good),passing=len(eligible),lowest_P=whole,lowest_Q=cycle,
               eligible_lowest_P=qualified,eligible_lowest_Q=qcycle,selection_change=status,
               Q_to_P_change=(cycle!=whole if len(good)==12 else None),
               eligible_Q_to_P_change=(qcycle!=qualified if len(good)==12 and eligible else None))
    return row

def phase_table(key,group):
    base,mount,V,ms=key
    assert len(group)==(1 if base=='stationary' else 24)
    good=[r for r in group if r['status']=='complete']
    row=dict(base=base,mount=mount,V=V,ms=ms,planned=len(group),complete=len(good),
             passes=sum(x['eligible']=='True' for x in good),
             relaxed=sum(x['relaxed']=='True' for x in good),
             reversals=sum(x['comparison']=='first_to_full_reversal' for x in good))
    if good:
        row['median_G']=median(x['G'] for x in good) if base!='stationary' else None
        for k,sign in [('G',1),('delta_N',-1),('p_P',-1),('p_s_max_mm',-1),('p_R_min',1)]:
            x=min(good,key=lambda v:(sign*v[k],v['pair_id']))
            prefix=('min_' if sign==1 else 'max_')+k
            row[prefix]=x[k]
            row[prefix+'_phase']=x['phase']
            row[prefix+'_id']=x['pair_id']
    return row

def summarize(folder,dest):
    dest.mkdir(parents=True,exist_ok=True)
    out=[]
    groups=defaultdict(list)
    phases=defaultdict(list)
    cross=Counter()
    extra=[]
    bands=Counter()
    rect=[]
    for x in stream(folder):
        e=evaluate(x)
        assert e['eligibility']==x['eligibility']
        out.append(e)
        if x['study']=='interior':
            rect.append(e)
        if x['study'] not in ('regular','probe'):
            continue
        groups[x['study'],x['arrival_id']].append(x)
        if x['study']=='regular':
            phases[x['base'],x['mount'],x['V'],x['ms']].append(x)
        cross[x['study'],x['base'],x['G1_class'] or 'unresolved',x['G_class'] or 'unresolved']+=1
        if x['status']!='complete':
            continue
        for threshold in ('0','10','50','100'):
            q=float(x['G1_'+threshold])
            rev=q>.5 and x['G_class']=='amplification'
            bands[x['study'],x['base'],threshold,rev,x['p_peak_episode']=='1',x['cycle_'+threshold]]+=1
        if e['common_N']=='new_fail' or e['common_mm']=='new_fail':
            extra.append(e)
    keys=list(dict.fromkeys(k for r in out for k in r))
    with (dest/'screen.csv.gz').open('xb') as raw, gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0) as comp, io.TextIOWrapper(comp,newline='') as f:
        writer=csv.DictWriter(f,keys,lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
    tabs=dest/'tables'
    tabs.mkdir(exist_ok=True)
    decisions=[selection(group,rule) for group in groups.values() for rule in ('eligible','relaxed')]
    write_csv(tabs/'selection.csv',decisions)
    write_csv(tabs/'phase.csv',[phase_table(key,val) for key,val in phases.items()])
    write_csv(tabs/'neighborhood.csv',rect)
    with (tabs/'new_excess.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,keys,lineterminator='\n')
        writer.writeheader()
        writer.writerows(extra)
    write_csv(tabs/'sensitivity.csv',[dict(study=s,base=b,threshold_um=h,
              diagnostic_reversal=r,first_episode=ep,peak_cycle=j,n=n) for (s,b,h,r,ep,j),n in sorted(bands.items())])
    codes=['reduction','within_band','amplification','unresolved']
    table=[dict(study=s,base=b,G1_class=i,G_class=j,n=cross[s,b,i,j])
           for s in ('regular','probe') for b in BASES if s!='probe' or b!='stationary'
           for i,j in product(codes,codes)]
    assert sum(r['n'] for r in table)==48960 and sum(r['n'] for r in table if r['study']=='regular')==47040
    write_csv(tabs/'classification.csv',table)
    print('New common-limit violations',len(extra))
    print(Counter((r['study'],r['rule'],r['selection_change']) for r in decisions))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    summarize(args.archive,args.out)
