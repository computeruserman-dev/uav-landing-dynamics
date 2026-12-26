"""Extra R3 resolution diagnostic. Short runs never enter the main cache."""
import argparse
import csv
import gzip
import io
import json
import math
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from design import G, approach, key
from run import fingerprint, iter_stage, load_raw, sha


def select(work):
    # Each shared rigid history appears once within an arrival.
    records={}
    for stage in ('regular','probe'):
        assert sha(work/(stage+'.jsonl'))==(work/(stage+'.sha')).read_text().split()[1]
        for row in iter_stage(work,stage):
            for side in 'rp':
                aid=row[side+'_id']
                if aid in records:
                    assert side=='r' and records[aid][1]['arrival_id']==row['arrival_id']
                    continue
                data={k:row[k] for k in ('pair_id','arrival_id','dt','window','base','V','ms','phase',
                        'mount','change','mass','k','alpha','shape')}
                records[aid]=(stage,data,side,aid)
    assert len(records)==53040
    return list(records.values())


def horizon(d,h):
    # Finish beyond the first trough or separation and every governing peak.
    # Keep the end more than the contact-time tolerance from an existing event.
    assert d['Q'] is not None and d['cycles'][0][-1]
    end=max(.35,d['P_s']+.002,d['Q_s']+.002,d['cycles'][0][3]+.002)
    times=[e[0] for e in d['events']]+[c[3] for c in d['cycles'] if c[-1]]
    for t in sorted(times):
        if abs(t-end)<=.001:
            end=t+.002
    return math.ceil(end/h)*h


def compare(study,spec,side,uid,primary,x,h,end):
    issue=[]
    def delta(k):
        err=abs(primary[k]-x[k])
        if err>max(G['force_floor_N'],G['force_relative']*abs(x[k])):
            issue.append(k)
        return err
    q,p=delta('Q'),delta('P')
    if x['stop'] or x['energy_rel']>G['energy_relative']:
        issue.append('stop_or_energy')
    if x['grazing'] or primary['grazing']:
        issue.append('grazing')
    for k in ['peak_episode','peak_cycle']:
        if x[k]!=primary[k]:
            issue.append(k)
    events=[e for e in primary['events'] if e[0]<=end]
    extra=x['events']
    event_error=None
    if [e[1:3] for e in events]!=[e[1:3] for e in extra]:
        issue.append('events')
    else:
        event_error=max(abs(a[0]-b[0]) for a,b in zip(events,extra))
        if event_error>G['event_s']:
            issue.append('event_time')
    def troughs(record):
        return [c for c in record['cycles'] if c[-1]==1 and c[3]<=end]
    t,u=troughs(primary),troughs(x)
    trough_error=None
    if [c[:2] for c in t]!=[c[:2] for c in u]:
        issue.append('troughs')
    else:
        trough_error=max((abs(a[3]-b[3]) for a,b in zip(t,u)),default=0.)
        if trough_error>G['event_s']:
            issue.append('trough_time')
    return dict(study=study,run_id=uid,attempt_id=primary['id'],arrival_id=spec['arrival_id'],
                pair_id=spec['pair_id'] if side=='p' else '',side=side,
                dt_s=spec['dt'],test_dt_s=h,test_end_s=end,test_energy_rel=x['energy_rel'],
                Q_N=primary['Q'],test_Q_N=x['Q'],abs_Q_N=q,P_N=primary['P'],test_P_N=x['P'],abs_P_N=p,
                episode=primary['peak_episode'],test_episode=x['peak_episode'],
                cycle=primary['peak_cycle'],test_cycle=x['peak_cycle'],
                events=len(events),test_events=len(extra),max_event_s=event_error,
                troughs=len(t),test_troughs=len(u),max_trough_s=trough_error,
                min_fall_mm=min((c[6]-c[8] for c in u),default=None),flag='|'.join(issue))


def block(work,records):
    prepare=[]
    lines=[]
    for study,spec,side,aid in records:
        d=load_raw(work,aid)
        a=approach(spec,side)
        uid=a['run_id']
        assert key([uid,a['args'],spec['dt'],spec['window']])==aid
        h=min(spec['dt']/2,31.25e-6)
        end=horizon(d,h)
        lines.append(' '.join(map(str,[uid,h,end,*a['args'],'-']))+'\n')
        prepare.append((study,spec,side,uid,d,h,end))
    raw=subprocess.check_output([work/'integrate'],input=''.join(lines).encode()).splitlines()
    assert len(raw)==len(prepare)
    out=[]
    for (study,spec,side,uid,d,h,end),line in zip(prepare,raw):
        x=json.loads(line)
        assert x['id']==uid
        out.append(compare(study,spec,side,uid,d,x,h,end))
    return out


def run(work,dest):
    assert fingerprint()==json.loads((work/'inputs.json').read_text())
    assert sha(work/'integrate')==(work/'binary.sha').read_text()
    records=select(work)
    assert not dest.exists()
    out=[]
    tasks=[records[i:i+100] for i in range(0,len(records),100)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for batch in pool.map(lambda jobs:block(work,jobs),tasks):
            for row in batch:
                if row['flag']:
                    print(row,flush=True)
            out.extend(batch)
            if len(out)%5000==0:
                print(len(out),'transients checked',flush=True)
    assert len({r['run_id'] for r in out})==len(out)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as sink, gzip.GzipFile(filename='',mode='wb',fileobj=sink,mtime=0) as z:
        with io.TextIOWrapper(z,encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,list(out[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(out)


def audit(table):
    """Check the derivative table offline. Keep flagged comparisons separate."""
    def sign(x,guard):
        return int(x>guard)-int(x< -guard)
    counts=Counter()
    flags=Counter()
    metrics=Counter()
    changes=Counter()
    runs=set()
    with gzip.open(table,'rt',newline='') as f:
        for row in csv.DictReader(f):
            uid=row['run_id']
            assert uid not in runs and row['side'] in ('r','p')
            runs.add(uid)
            counts[row['study'],row['side']]+=1
            flags[row['flag']]+=1
            h=float(row['test_dt_s'])
            assert 0<h<=min(float(row['dt_s'])/2,31.25e-6) and float(row['test_end_s'])>=.35
            for col in ('abs_P_N','abs_Q_N','max_event_s','max_trough_s','test_energy_rel','test_end_s'):
                if row[col]:
                    metrics[col]=max(metrics[col],float(row[col]))
            for peak in ('P_N','Q_N'):
                diff=abs(float(row[peak])-float(row['test_'+peak]))
                assert diff==float(row['abs_'+peak])
            if not row['flag']:
                for col in ('episode','cycle','events','troughs'):
                    assert row[col]==row['test_'+col]
                assert max(float(row['max_event_s']),float(row['max_trough_s']))<=G['event_s']
            if row['side']=='r':
                assert uid=='r'+row['arrival_id'][1:] and not row['pair_id']
                ref=row
                continue
            assert uid=='c'+row['pair_id'][1:] and row['arrival_id']==ref['arrival_id']
            if row['flag'] or ref['flag']:
                changes['flagged_pairs']+=1
                continue
            for peak,measure in [('P_N','G'),('Q_N','G1')]:
                a,b=[100*(1-float(row[k])/float(ref[k])) for k in (peak,'test_'+peak)]
                metrics[measure+'_drift_pp']=max(metrics[measure+'_drift_pp'],abs(a-b))
                changes[measure+'_sign']+=sign(a,0)!=sign(b,0)
                changes[measure+'_class']+=sign(a,.5)!=sign(b,.5)
    assert counts=={('regular','r'):3920,('regular','p'):47040,
                   ('probe','r'):160,('probe','p'):1920}
    print(len(runs),dict(flags))
    print(dict(metrics))
    print(dict(changes))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path,nargs='?')
    parser.add_argument('dest',type=Path,nargs='?')
    parser.add_argument('--audit',type=Path,help='Audit an existing gzip table without running the solver')
    args=parser.parse_args()
    if args.audit:
        audit(args.audit)
    elif args.work and args.dest:
        run(args.work,args.dest)
        audit(args.dest)
    else:
        parser.error('Provide a working directory and new destination or --audit TABLE')
