"""Check the H032 archive and reconstruct every paired comparison."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from math import pi,cos,sin,radians
from pathlib import Path
import local
from check_transient import selected,roll,ROOT,tag,Landing,read,write_table,m,cfg,metrics,primary
from roll import near,num,label,jobs


def approach(case,r):
    # Direct cosine and sine expressions, with a separate fixed bracket.
    d,amp,f,psi=case.job
    omega=2*pi*f
    def tip(t,i):
        x,y=m.feet[i]
        h=case.base-case.stroke+x*case.pitch
        return (h.real*cos(m.w*t)-h.imag*sin(m.w*t)
                -y*amp*.001*cos(omega*t+radians(psi)))
    roots=sorted((m.zero(lambda t:-case.speed*t-tip(t,i),-.01,.01),i) for i in range(4))
    tc=roots[0][0]
    near(tc,r['contact_s'],1e-12)
    chosen=sorted(i for t,i in roots if t-tc<=num['tie_s'])
    assert ''.join(str(i+1) for i in chosen)==r['first_feet']
    eps=1e-7
    speed=max(case.speed+(tip(tc+eps,i)-tip(tc-eps,i))/(2*eps) for i in chosen)
    near(speed,r['closing_m_s'])
    return dict(run=r['run'],first_feet=r['first_feet'],second_free_delay_ns=1e9*(roots[1][0]-tc),
                **{f'group_{ns}ns':sum(t-tc<=ns*1e-9 for t,i in roots) for ns in (1,10,100)})


def check_events(row,events):
    active=set()
    flights=[]
    prev=-1
    for e in events:
        t=e['elapsed_s']
        assert prev<=t<=cfg['event_window_s']
        prev=t
        i=e['foot']
        if e['event']=='strike':
            assert i not in active and float(e['gap_rate_m_s'])<0
            if not active and t>0:
                flights.append(t-opened)
            active.add(i)
        else:
            assert e['event']=='release' and i in active and float(e['gap_rate_m_s'])>0
            active.remove(i)
            if not active:
                opened=t
    assert len(active)==4 and len(flights)==int(row['recontacts'])
    near(min(flights),row['min_flight_s'])
    near(events[3]['elapsed_s']*1e6,row['strike_span_us'])
    assert float(row['late_gap_m'])<-cfg['late_compression_guard_m']
    assert float(row['late_rate_m_s'])*float(row['step_s']) < -float(row['late_gap_m'])


def check_run(series,gate,events,fine):
    a,r=series
    assert a['retained']=='False' and r['retained']=='True'
    assert gate['passed']==gate['sequence_same']==gate['final']=='True'
    for field,limit in [('event_change_s','event_s'),('load_change','peak_relative'),('travel_change_m','travel_m')]:
        assert 0<=float(gate[field])<=num[limit]
    for x,dt in zip(series,roll.steps):
        near(dt,x['step_s'])
        assert x['status']=='resolved' and float(x['duration_s'])==cfg['periods']*cfg['common_s']
        assert float(x['energy_error'])<=num['balance_relative']
        assert float(x['tail_gap_m'])<0 and float(x['approach_bound_m_s'])<1
        for j in (1,2):
            assert float(x[f'dq{j}_m'])<=num['repeat_m']
            assert float(x[f'dv{j}_m_s'])<=num['repeat_m_s']
        assert float(x['gear_max_m'])<m.limit and float(x['stroke_max_m'])<m.pad['compression_m']
        assert float(x['stroke_min_m'])>-m.pad['extension_m']
        near(x['az_max_m_s2'],float(x['peak_N'])/m.m-m.g)
        near(x['leg_N'],max(float(x[f'N{i}_max_N']) for i in range(1,5)))
        near(x['peak_N'],max(float(x['first_N']),float(x['later_N'])))
        assert x['peak_episode']=='1' and float(x['peak_s'])<float(x['first_end_s'])
        assert x['recontacts']==r['recontacts'] and x['first_feet']==r['first_feet']
    for key in ['peak_N','first_N','cycle_N','leg_N',*(f'N{i}_max_N' for i in range(1,5))]:
        assert abs(float(a[key])/float(r[key])-1)<num['peak_relative']
    for key in ['stroke_min_m','stroke_max_m','gear_max_m',*(f'leg{i}_max_m' for i in range(1,5))]:
        assert abs(float(a[key])-float(r[key]))<num['travel_m']
    check_events(r,events)
    assert len(fine)==2
    for j,t in enumerate(fine):
        near(t['step_s'],roll.steps[-1]/(2**(1+j)))
        assert 0<float(t['peak_s'])<float(r['first_end_s'])
        assert abs(float(t['span_us'])-float(r['strike_span_us']))<.01
        for key in ('peak_N','leg_N'):
            assert abs(float(r[key])/float(t[key])-1)<=num['peak_relative']
        if r['kind']=='C':
            assert int(t['early_returns'])==int(r['recontacts'])
            assert abs(float(t['max_mm'])-1000*float(r['stroke_max_m']))<=1000*num['travel_m']
            assert (float(t['min_gap_max_um'])>0)==(float(t['full_open_ms'])>0)


def mirror(a,b,events):
    left=metrics.sequence(events[a['run']])
    right=metrics.sequence(events[b['run']])
    assert len(left)==len(right)
    for (t,seq),(u,rev) in zip(left,right):
        assert {(5-i,kind) for i,kind in seq}==rev
    timing=max(abs(t-u) for (t,_),(u,_) in zip(left,right))
    legs=max(abs(float(a[f'N{i}_max_N'])-float(b[f'N{5-i}_max_N'])) for i in range(1,5))
    force=abs(float(a['peak_N'])-float(b['peak_N']))
    assert legs<1.e-7 and force<1.e-7 and timing<1.e-8
    for key in ['stroke_min_m','stroke_max_m','gear_max_m','contact_s','closing_m_s','recontacts']:
        near(a[key],b[key])
    return dict(left=a['run'],right=b['run'],force_difference_N=force,
                max_leg_difference_N=legs,max_event_difference_s=timing)


def load(folder):
    roll.verify_inputs()
    for path,sha in json.loads((folder/'inputs.json').read_text())['sha256'].items():
        assert roll.digest(ROOT/path)==sha
    runs,events,fine=defaultdict(list),defaultdict(list),defaultdict(list)
    gates={}
    for source in (folder,folder/'supplement',folder/'local'):
        for r in read(source/'runs.csv'):
            runs[r['run']].append(r)
        for e in read(source/'events.csv'):
            e.update(foot=int(e['foot']),elapsed_s=float(e['elapsed_s']))
            events[e['run']].append(e)
        for gate in read(source/'refinement.csv'):
            assert gate['run'] not in gates
            gates[gate['run']]=gate
    for source in [folder,folder/'local']:
        for t in read(source/'transient.csv'):
            fine[t['run']].append(t)
    tasks=jobs()+jobs(True)+local.jobs()
    expected={tag(j,k) for j in tasks for k in 'BC'}
    assert len(expected)==432 and expected==runs.keys()==events.keys()==fine.keys()==gates.keys()
    onsets,mirrors=[],[]
    for job in tasks:
        d,amp,f,psi=job
        for k in 'BC':
            n=tag(job,k)
            r=runs[n][-1]
            assert (int(r['base_deg']),float(r['roll_mrad']),float(r['roll_Hz']),int(r['roll_deg']))==job
            check_run(runs[n],gates[n],events[n],fine[n])
            onsets.append(approach(Landing(k,job),r))
            if amp and psi<180:
                other=runs[tag((d,amp,f,psi+180),k)][-1]
                mirrors.append(mirror(r,other,events))
    assert len(mirrors)==208
    assert len(read(folder/'regression.csv'))==32
    for x in read(folder/'regression.csv'):
        assert float(x['peak_error_N'])<1.e-8
    replay=read(folder/'pilot_replay.csv')
    names={tag(j,k) for j,k in selected()}
    assert len(replay)==len(names)==30 and {r['run'] for r in replay}==names
    for r in replay:
        assert float(r['force_N'])<1e-5 and float(r['gap_m'])<1e-9 and float(r['max_event_s'])<1e-7
    counts=Counter()
    with gzip.open(folder/'traces.csv.gz','rt') as fh:
        for r in csv.DictReader(fh):
            near(r['sum_N'],sum(float(r[f'N{i}_N']) for i in range(1,5)))
            near(r['elapsed_s'],counts[r['run']]*roll.steps[-1])
            counts[r['run']]+=1
    assert counts.keys()==names and set(counts.values())=={1+round(cfg['trace_s']/roll.steps[-1])}
    short=read(folder/'local/shortest.csv')
    assert len(short)==4 and min(float(r['mid_min_gap_um']) for r in short)>1e6*num['open_m']
    return runs,fine,onsets,mirrors


def compare(job,runs,fine,stage):
    d,amp,f,psi=job
    b,c=[tag(job,k) for k in 'BC']
    b0,c0=[tag((d,0,0,0),k) for k in 'BC']
    def ratio(n1,n2,level,col='peak_N'):
        store,index=(runs,level) if level<2 else (fine,level-2)
        return float(store[n2][index][col])/float(store[n1][index][col])
    eta=ratio(b,c,1)
    first=ratio(b,c,1,'first_N')
    directions=[label(ratio(b,c,i)) for i in range(4)]
    assert len(set(directions))==1 and label(ratio(b,c,0,'first_N'))==label(first)
    item=dict(stage=stage,base_deg=d,roll_mrad=amp,roll_Hz=f,roll_deg=psi,B=b,C=c,
              eta_first=first,eta_whole=eta,reduction_pct=100*(1-eta),direction=label(eta),
              reversal=label(eta)!=label(first),level4_pct=100*(1-ratio(b,c,3)),
              delta_reduction_pp=100*(ratio(b0,c0,3)-ratio(b,c,3)),
              delta_level3_pp=100*(ratio(b0,c0,2)-ratio(b,c,2)),
              leg_reduction_pct=100*(1-ratio(b,c,3,'leg_N')))
    for k,n,n0 in [('B',b,b0),('C',c,c0)]:
        x=runs[n][-1]
        for col in ('first_feet','strike_span_us','closing_m_s','recontacts','peak_N','leg_N',
                    'later_N','peak_episode','az_max_m_s2'):
            item[k+'_'+col]=x[col]
        for key in ('leg_N','peak_N'):
            for i in (0,1):
                item[f'{k}_delta{i+3}_{key}']=float(fine[n][i][key])-float(fine[n0][i][key])
        item[k+'_leg_spread_N']=max(float(fine[n][1][f'N{i}_N']) for i in range(1,5))-min(
            float(fine[n][1][f'N{i}_N']) for i in range(1,5))
        item[k+'_gear_mm']=1000*float(x['gear_max_m'])
    x=runs[c][-1]
    item.update(min_mm=1000*float(x['stroke_min_m']),max_mm=1000*float(x['stroke_max_m']),
                delta_stroke_mm=float(fine[c][1]['max_mm'])-float(fine[c0][1]['max_mm']),
                min_mount_N=x['reaction_N'],gap_um=fine[c][1]['min_gap_max_um'],
                full_open_ms=fine[c][1]['full_open_ms'])
    return item


def summarize(rows):
    groups=defaultdict(list)
    for r in rows:
        groups[r['stage'],r['roll_mrad'],r['roll_Hz']].append(r)
    for (stage,amp,f),group in groups.items():
        row=dict(stage=stage,roll_mrad=amp,roll_Hz=f,pairs=len(group),
                 lower=sum(x['direction']=='lower' for x in group),
                 reversals=sum(x['reversal'] for x in group))
        for k in 'BC':
            row[k+'_single_first']=sum(len(x[k+'_first_feet'])==1 for x in group)
            for count in ([6,7,8,9] if k=='B' else [2,3]):
                row[f'{k}_with_{count}_returns']=sum(int(x[k+'_recontacts'])==count for x in group)
        for col in ('reduction_pct','leg_reduction_pct','delta_reduction_pp','B_strike_span_us',
                    'C_strike_span_us','B_peak_N','C_peak_N','B_leg_N','C_leg_N','B_delta4_leg_N',
                    'C_delta4_leg_N','C_delta4_peak_N','C_leg_spread_N','max_mm','delta_stroke_mm',
                    'min_mount_N','gap_um','full_open_ms'):
            for fn in (min,max):
                row[fn.__name__+'_'+col]=fn(float(x[col]) for x in group)
        yield row


def run(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    runs,fine,onsets,mirrors=load(folder)
    rows=[compare(j,runs,fine,stage) for stage,tasks in [('main',jobs()),('supplement',jobs(True)),
          ('local',local.jobs())] for j in tasks]
    assert len(rows)==216
    summary=list(summarize(rows))
    assert len(summary)==15
    for stem,items in [('pairs',rows),('summary',summary),('mirrors',mirrors),('onsets',onsets)]:
        write_table(out/(stem+'.csv'),items)
    print(len(runs),'histories,',len(mirrors),'mirror comparisons',Counter(x['direction'] for x in rows))
    for col in ('delta_reduction_pp','C_delta4_leg_N','C_delta4_peak_N','B_delta4_leg_N','gap_um'):
        vals=[float(x[col]) for x in rows]
        print(col,min(vals),max(vals))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.folder,args.output)
