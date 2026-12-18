"""Check H033 records, reconstruct approach and form phase-matched comparisons."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from math import pi,cos,sin
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_thrust'))
import thrust as t
import refine
import crossover
from thrust import cfg,label,m,near,num,phases,read,steps,tag,weight,write_table


def check_input(job,r):
    # Propagate each free segment from the initial state with a linear
    # acceleration and then, if needed, continue in ballistic flight.
    mode,d,shift,phase=job
    k=r['kind']
    tc=float(r['contact_s'])
    start=shift*.001 if mode=='clock' else tc+(.0005*d if mode=='hold' else 0)
    D=0. if mode=='hold' else .001*d
    near(start,r['trigger_s'])
    near(start+D,r['off_s'])
    near((phase+360*m.freq*tc)%360,r['contact_deg'])
    v=-cfg['descent_m_s']
    if tc<=start:
        z=v*tc
    else:
        h=min(D,tc-start)
        z=v*start+v*h
        if h>0:
            a=-m.g*h/D
            z+=a*h*h/6
            v+=a*h/2
        b=tc-start-h
        z+=v*b-m.g*b*b/2
        v-=m.g*b
    near(-v,r['descent_at_touch_m_s'])
    case=m.Landing(k,phase)
    assert float(r['approach_bound_m_s'])<cfg['descent_m_s']
    gaps=[]
    speeds=[]
    for x,y in m.feet:
        h0=case.base-case.stroke+x*case.pitch
        gaps.append(z-h0.real*cos(m.w*tc)+h0.imag*sin(m.w*tc))
        speeds.append(-v-m.w*(h0.real*sin(m.w*tc)+h0.imag*cos(m.w*tc)))
    near(min(gaps),0,1.e-11)
    chosen=[i for i in range(4) if abs(gaps[i])<1e-10]
    assert ''.join(str(i+1) for i in chosen)==r['first_feet']
    near(max(speeds[i] for i in chosen),r['closing_m_s'])
    before=max(0,start-tc)
    remaining=max(0.,start+D-max(tc,start))
    impulse=weight*(before+(.5*remaining**2/D if D else 0.))
    near(impulse,r['impulse_Ns'])
    near(weight if start>tc else (weight*remaining/D if D else 0),r['thrust_at_touch_N'])
    az_t=tc+float(r['az_time_s'])
    T=float(r['thrust_at_az_N'])
    if not D and abs(az_t-start)<1e-10:
        assert min(abs(T),abs(T-weight))<1e-7
    else:
        force=weight if az_t<start else (max(0.,weight*(start+D-az_t)/D) if D else 0)
        near(T,force,1e-7)
    near(r['az_max_m_s2'],(float(r['force_at_az_N'])+T)/m.m-m.g)
    if mode=='touch' or mode=='hold':
        near(impulse,weight*d/2000)
    if mode=='clock' and shift<0:
        assert -v>cfg['descent_m_s']


def check_events(row,events):
    prev=-1
    active=set()
    flights=[]
    for e in events:
        foot=e['foot']
        time=float(e['elapsed_s'])
        assert prev<=time<=cfg['handoff_cycles']*t.period+cfg['tail_capture_s']
        prev=time
        if e['event']=='strike':
            assert foot not in active and float(e['gap_rate_m_s'])<0
            if not active and time>0:
                flights.append((opened,time))
            active.add(foot)
        else:
            assert e['event']=='release' and foot in active and float(e['gap_rate_m_s'])>0
            active.remove(foot)
            if not active:
                opened=time
    assert len(active)==4 and len(flights)==int(row['recontacts'])
    near(flights[0][0],row['first_end_s'])
    near(flights[0][1],row['first_return_s'])
    near(max(float(row['first_N']),float(row['later_N'])),row['peak_N'])
    assert float(row['late_gap_m'])<-.0001 and float(row['late_peak_N'])<=float(row['later_N'])
    assert int(row['peak_episode'])==1+sum(b<=float(row['peak_s']) for a,b in flights)


def check_one(job,k,series,gate,events,early):
    a,r=series
    assert a['retained']=='False' and r['retained']=='True'
    assert gate['passed']==gate['sequence_same']==gate['final']=='True'
    for key,limit in [('load_change','peak_relative'),('az_change','peak_relative'),
                      ('event_change_s','event_s'),('travel_change_m','travel_m')]:
        assert 0<=float(gate[key])<=num[limit]
    assert r['recontacts']==a['recontacts'] and r['first_feet']==a['first_feet']
    for x,dt in zip(series,steps[:2]):
        assert x['kind']==k and (x['program'],float(x['scale_ms']),float(x['clock_shift_ms']),int(x['base_deg']))==job
        near(dt,x['step_s'])
        near(x['duration_s'],cfg['cycles'][0]*t.period)
        check_input(job,x)
        assert x['status']=='resolved' and float(x['gear_max_m'])<m.limit
        assert -m.pad['extension_m']<float(x['stroke_min_m'])<=float(x['stroke_max_m'])<m.pad['compression_m']
        assert all(float(x[key])<=num[key] for key in ('repeat_m','repeat_m_s'))
        near((float(x['early_error_J'])+float(x['tail_error_J']))/(.5*m.m*float(x['descent_at_touch_m_s'])**2),
             x['energy_error'])
        assert float(x['energy_error'])<=num['balance_relative']
    for col in ('peak_N','first_N','az_max_m_s2','cycle_N',*(f'N{i}_max_N' for i in range(1,5))):
        assert abs(float(a[col])/float(r[col])-1)<=num['peak_relative']
    for col in ('gear_max_m','stroke_min_m','stroke_max_m'):
        assert abs(float(a[col])-float(r[col]))<=num['travel_m']
    check_events(r,events)
    assert len(early)==2
    for x,dt in zip(early,steps[2:]):
        near(x['step_s'],dt)
        near(x['impulse_Ns'],r['impulse_Ns'])
        assert float(x['peak_s'])<float(r['first_end_s'])
        for col,other in [('peak_N','peak_interp_N'),('az_max_m_s2','az_max_m_s2')]:
            assert abs(float(r[col])/float(x[other])-1)<num['peak_relative']
        for col in ('gear_max_m','stroke_max_m'):
            assert abs(float(r[col])-float(x[col]))<num['travel_m']
        assert abs(float(x['work_parts_J'])-float(x['thrust_work_J']))<1e-6
        assert abs(float(r['thrust_work_J'])-float(x['work_parts_J']))<5e-6
        assert abs(float(x['first_return_s'])-float(r['first_return_s']))<num['event_s']
        assert int(x['events'])==sum(float(e['elapsed_s'])<=cfg['trace_s'] for e in events)


def controls(folder,runs):
    old={(r['run'],float(r['step_s'])):r for r in read(t.ref)}
    checks=read(folder/'regression.csv')
    assert len(checks)==32 and max(float(r['peak_error_N']) for r in checks)<1.e-7
    for rec in checks:
        prior=old[rec['prior'],float(rec['step_s'])]
        row=next(r for r in runs[rec['run']] if r['step_s']==rec['step_s'])
        for col in ('first_N','peak_N','recontacts','az_max_m_s2','stroke_min_m','stroke_max_m'):
            near(row[col],prior[col])
    limits=defaultdict(list)
    for r in read(folder/'limit.csv'):
        limits[r['kind'],int(r['base_deg'])].append(r)
    assert len(limits)==16
    for group in limits.values():
        assert [float(x['duration_ms']) for x in group]==cfg['limit_ms']
        for key in ('error_N','error_az_m_s2'):
            a,b,c=[float(x[key]) for x in group]
            assert a>b>c>0 and c<.001 and 9.8<a/b<10.2 and 9.8<b/c<10.2
    counts=Counter()
    with gzip.open(folder/'traces.csv.gz','rt') as stream:
        for x in csv.DictReader(stream):
            name=x['run']
            near(float(x['az_m_s2']),(float(x['force_N'])+float(x['thrust_N']))/m.m-m.g)
            near(x['elapsed_s'],counts[name]*steps[1])
            counts[name]+=1
    assert counts.keys()=={tag(j,k) for j in t.jobs() if j[3] in cfg['trace_phase_deg'] for k in 'BC'}
    assert set(counts.values())=={1+round(cfg['trace_s']/steps[1])}


def load(folder):
    t.preflight()
    for path,sha in json.loads((folder/'inputs.json').read_text())['sha256'].items():
        assert t.digest(ROOT/path)==sha,path
    runs,events,early=defaultdict(list),defaultdict(list),defaultdict(list)
    gates={}
    for source in (folder,folder/'refined',folder/'crossover'):
        for stem,store in [('runs',runs),('events',events),('transient',early)]:
            for x in read(source/(stem+'.csv')):
                store[x['run']].append(x)
        for g in read(source/'refinement.csv'):
            assert g['run'] not in gates
            gates[g['run']]=g
    jobs=t.jobs()+refine.jobs()+crossover.jobs()
    keys={tag(j,k) for j in jobs for k in 'BC'}
    assert len(keys)==608 and keys==runs.keys()==events.keys()==gates.keys()==early.keys()
    for j in jobs:
        for k in 'BC':
            n=tag(j,k)
            check_one(j,k,runs[n],gates[n],events[n],early[n])
    controls(folder,runs)
    return runs,early


def compare(job,stage,runs,early):
    mode,d,shift,phase=job
    b,c=[tag(job,k) for k in 'BC']
    def ratio(i,key='peak_N'):
        table=runs if i<2 else early
        if key=='peak_N' and i>=2:
            key='peak_interp_N'
        return float(table[c][i%2][key])/float(table[b][i%2][key])
    eta=ratio(1)
    first=ratio(1,'first_N')
    az=ratio(1,'az_max_m_s2')
    assert all(label(ratio(i))==label(eta) and label(ratio(i,'az_max_m_s2'))==label(az) for i in range(4))
    assert label(ratio(0,'first_N'))==label(first)
    rec=dict(stage=stage,program=mode,scale_ms=d,clock_shift_ms=shift,base_deg=phase,B=b,C=c,
             ramp_ms=0 if mode=='hold' else d,hold_ms=d/2 if mode=='hold' else 0,
             eta_first=first,eta_whole=eta,eta_az=az,reduction_pct=100*(1-eta),az_reduction_pct=100*(1-az),
             direction=label(eta),az_direction=label(az),reversal=label(eta)!=label(first),
             level3_pct=100*(1-ratio(2)),level4_pct=100*(1-ratio(3)))
    for k,n in [('B',b),('C',c)]:
        r=runs[n][-1]
        for col in ('contact_s','closing_m_s','impulse_Ns','thrust_work_J','first_N','later_N','peak_N',
                    'peak_s','peak_episode','az_max_m_s2','az_time_s','thrust_at_az_N','recontacts'):
            rec[k+'_'+col]=float(r[col])
        rec[k+'_gear_mm']=1000*float(r['gear_max_m'])
    r=runs[c][-1]
    rec.update(min_mm=1000*float(r['stroke_min_m']),max_mm=1000*float(r['stroke_max_m']),
               min_mount_N=float(r['min_mount_N']),C_fine_N=float(early[c][-1]['peak_interp_N']),
               C_fine_az_m_s2=float(early[c][-1]['az_max_m_s2']))
    return rec


def contrasts(data):
    for (mode,d,offset,p),r in data.items():
        targets=[]
        if mode=='hold':
            targets.append(('hold_minus_ramp',('touch',d,0,p)))
        if mode=='clock' and offset==0:
            targets.append(('clock_minus_touch',('touch',d,0,p)))
        if mode=='clock' and offset:
            targets.append(('offset_minus_nominal',('clock',0,0,p)))
        if (mode,d,offset)!=('touch',0,0):
            targets.append(('versus_step',('touch',0,0,p)))
        for contrast,j in targets:
            x=data[j]
            item=dict(contrast=contrast,program=mode,scale_ms=d,clock_shift_ms=offset,base_deg=p,
                      test=r['C'],reference=x['C'])
            for col in ('C_peak_N','C_az_max_m_s2','C_fine_N','C_fine_az_m_s2','C_closing_m_s',
                        'C_thrust_work_J','C_impulse_Ns','max_mm','C_recontacts','B_peak_N',
                        'reduction_pct','level4_pct','az_reduction_pct'):
                item['delta_'+col.replace('_pct','_pp')]=r[col]-x[col]
            if mode in ('touch','hold'):
                near(item['delta_C_closing_m_s'],0)
            if contrast=='hold_minus_ramp':
                near(item['delta_C_impulse_Ns'],0)
            yield item


def summary(data):
    groups=defaultdict(list)
    for j,r in data.items():
        groups[j[:3]].append(r)
    for (mode,d,shift),rows in sorted(groups.items()):
        assert len(rows)==len(phases) and {r['base_deg'] for r in rows}==set(phases)
        row=dict(stage=rows[0]['stage'],program=mode,scale_ms=d,clock_shift_ms=shift,
                 ramp_ms=rows[0]['ramp_ms'],hold_ms=rows[0]['hold_ms'],pairs=len(rows),
                 lower=sum(r['direction']=='lower' for r in rows),
                 az_lower=sum(r['az_direction']=='lower' for r in rows),
                 reversals=sum(r['reversal'] for r in rows))
        for col in ('reduction_pct','az_reduction_pct','B_peak_N','C_peak_N','B_az_max_m_s2',
                    'C_az_max_m_s2','C_closing_m_s','C_thrust_work_J','C_impulse_Ns','B_recontacts','C_recontacts',
                    'max_mm','C_gear_mm','level4_pct','C_fine_N','C_fine_az_m_s2'):
            for fn in (min,max):
                r=fn(rows,key=lambda x:x[col])
                row[fn.__name__+'_'+col]=r[col]
                if col in ('C_peak_N','C_az_max_m_s2','max_mm','reduction_pct'):
                    row[fn.__name__+'_'+col+'_phase_deg']=r['base_deg']
        row['min_signed_mount_N']=min(r['min_mount_N'] for r in rows)
        row['max_up_mm']=max(0,-min(r['min_mm'] for r in rows))
        yield row


def timing(folder,early):
    checks=read(folder/'crossover/timing.csv')
    keys=set()
    for rec in checks:
        dt=float(rec['step_s'])
        n=rec['run']
        assert (n,dt) not in keys
        keys.add((n,dt))
        for s in ['before','after']:
            near(rec[s+'_m_s2'],(float(rec[s+'_N'])+float(rec[s+'_thrust_N']))/m.m-m.g)
        assert float(rec['before_ms'])<=float(rec['duration_ms'])<=float(rec['after_ms'])
        near(max(float(rec['before_m_s2']),float(rec['after_m_s2'])),early[n][steps[2:].index(dt)]['az_max_m_s2'])
    assert len(keys)==128


def audit(folder,out):
    runs,early=load(folder)
    timing(folder,early)
    data={j:compare(j,stage,runs,early) for stage,sequence in
          [('main',t.jobs()),('refined',refine.jobs()),('crossover',crossover.jobs())] for j in sequence}
    results={'pairs':list(data.values()),'summary':list(summary(data)),'contrasts':list(contrasts(data))}
    assert len(data)==304 and len(results['summary'])==38
    out.mkdir(exist_ok=True,parents=True)
    for key,rows in results.items():
        write_table(out/(key+'.csv'),rows)
    print('Verified',len(runs),'histories and',len(data),'pairs')
    print('Force',Counter(x['direction'] for x in data.values()),'acceleration',Counter(x['az_direction'] for x in data.values()))
    for key in ('peak_N','az_max_m_s2','gear_max_m','stroke_max_m','first_return_s'):
        other='peak_interp_N' if key=='peak_N' else key
        print('Largest full to fine change',key,max(abs(float(runs[n][-1][key])-float(early[n][-1][other])) for n in runs))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    audit(args.folder,args.output)
