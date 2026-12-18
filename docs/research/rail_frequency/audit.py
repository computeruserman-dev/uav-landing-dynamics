"""Verify H031 input and output data, then form phase-matched comparisons."""
import argparse
from collections import Counter,defaultdict
from cmath import exp
import csv
import gzip
import json
from math import pi, radians
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_frequency'))
import frequency as main
import transfer
from frequency import model,batch,base,cfg,read,plan,near,num,f0,v0,tag,phases,write_table


def design(folder):
    metadata=json.loads((folder/'inputs.json').read_text())
    for name,digest in metadata['sha256'].items():
        assert main.digest(ROOT/name)==digest,name
    expect=main.preflight()
    scan,extra=transfer.scan()
    saved=read(folder/'additional/transfer.csv')
    assert len(scan)==len(saved)==2001
    for x,y in zip(scan,saved):
        for key,v in x.items():
            near(v,y[key])
    for f in extra:
        with transfer.resolution(f):
            expect.extend(main.inputs(k,f) for k in plan['families'])
    raw=read(folder/'inputs.csv')+read(folder/'additional/inputs.csv')
    inputs={(x['family'],float(x['f_Hz'])):x for x in raw}
    assert len(raw)==len(inputs)==len(expect)==24
    for row in expect:
        x=inputs[row['family'],row['f_Hz']]
        for k,v in row.items():
            if k=='family' or v is None:
                continue
            near(x[k],v)
        # Independent scalar transfer magnitude and oscillator frequency.
        r=float(x['r'])
        damping=float(x['zeta'])
        amp=float(x['base_mm'])
        speed=2*pi*float(x['f_Hz'])*amp
        den=((1-r*r)**2+(2*damping*r)**2)**.5
        near(x['empty_stroke_mm'],amp*r*r/den)
        near(x['pad_speed_mm_s'],speed*(1+(2*damping*r)**2)**.5/den)
        near(x['base_speed_mm_s'],speed)
        near(x['r'],float(x['f_Hz'])/model.pad['unloaded_Hz'])
        if x['family']=='M':
            near(speed,1000*v0)
        assert float(x['max_free_tip_m_s'])<cfg['speed_m_s']
    return inputs,extra


def approach(row,p):
    # Reconstruct the local surface with the dimensional oscillator equation.
    f=float(row['f_Hz'])
    w=2*pi*f
    phase=radians(float(row['phase_deg']))
    t=float(row['contact_s'])
    rotor=exp(1j*(phase+w*t))
    b=float(p['base_mm'])/1000*rotor
    pitch=float(p['pitch_mrad'])/1000*rotor*exp(1j*float(p['pitch_phase_rad'] or 0))
    k,c,m=[float(p[key]) for key in ('K_N_m','C_N_s_m','pad_kg')]
    s=-m*w*w*b/(k-m*w*w+1j*c*w) if row['kind']=='C' else 0j
    near(row['initial_s_m'],s.real)
    near(row['initial_sd_m_s'],-w*s.imag)
    near(row['contact_phase_deg'],(float(row['phase_deg'])+360*f*t)%360)
    v=cfg['speed_m_s']
    surface=[b-s+x*pitch for x,y in model.feet]
    near(min(-v*t-h.real for h in surface),0)
    tips=[int(i)-1 for i in row['first_feet']]
    near(row['closing_m_s'],max(v-w*surface[i].imag for i in tips))
    if row['family']!='R':
        assert row['first_feet']=='1234'


def check_run(rows,gate,events,early,p):
    a,b=rows[-2:]
    f=float(b['f_Hz'])
    assert b['retained']=='True' and sum(x['retained']=='True' for x in rows)==1
    assert b['phase_deg']==b['base_phase_deg']
    approach(b,p)
    near(a['step_s'],gate['from_s'])
    near(b['step_s'],gate['to_s'])
    near(float(a['step_s']),2*float(b['step_s']))
    status=gate['outcome']
    if status!='unresolved':
        assert gate['sequence_same']=='True'
        for key,limit in [('load_change','peak_relative'),('travel_change_m','travel_m'),('event_change_s','event_s')]:
            assert 0<=float(gate[key])<=num[limit]
        for k in ('peak_N','first_N','cycle_N','N1_max_N','N2_max_N','N3_max_N','N4_max_N'):
            if a[k] and b[k]:
                assert abs(float(a[k])/float(b[k])-1)<=num['peak_relative']
        for k in ('gear_max_m','stroke_min_m','stroke_max_m'):
            assert abs(float(a[k])-float(b[k]))<=num['travel_m']
    for row in (a,b):
        near(row['speed_m_s'],cfg['speed_m_s'])
        near(row['az_max_m_s2'],float(row['peak_N'])/model.m-model.g)
        near(row['gear_max_m'],max(float(row[f'leg{i}_max_m']) for i in range(1,5)))
        near(row['min_clearance_m'],min(model.pad['compression_m']-float(row['stroke_max_m']),
             model.pad['extension_m']+float(row['stroke_min_m']),model.limit-float(row['gear_max_m'])))
        if status!='unresolved':
            assert float(row['energy_error'])<=num['balance_relative']
        if status=='complete':
            assert gate['passed']=='True' and not row['stop'] and row['status']=='resolved'
            assert float(row['min_clearance_m'])>0
            near(row['duration_s'],float(row['cycles'])/f)
            assert float(row['duration_s']) in (plan['duration_s'],2*plan['duration_s'])
            for k in ('repeat_m','repeat_m_s'):
                assert float(row[k])<=num[k]
        elif status=='censored':
            assert a['stop']==b['stop'] and a['stop']
            near(row['min_clearance_m'],0)
            assert abs(float(a['duration_s'])-float(b['duration_s']))<=num['event_s']
    if status=='unresolved':
        return
    active=set()
    previous=-1.
    strikes=[]
    for e in events:
        t=float(e['elapsed_s'])
        i=e['foot']
        assert previous<=t<=float(b['duration_s'])+1e-8
        previous=t
        if e['event']=='strike':
            assert i not in active and float(e['gap_rate_m_s'])<0
            if t>0 and not active:
                strikes.append(t)
            active.add(i)
        else:
            assert e['event']=='release' and float(e['gap_rate_m_s'])>0
            active.remove(i)
    assert len(strikes)==int(b['recontacts'])
    assert len(active)==4 or status!='complete'
    if strikes:
        near(strikes[0],b['first_recontact_s'])
        assert float(b['later_s'])>=strikes[0]
        near(max(float(b['first_N']),float(b['later_N'])),b['peak_N'])
    assert len(early)==2
    with transfer.resolution(f) as steps:
        for i,x in enumerate(early,2):
            near(x['step_s'],steps[i])
            assert x['stop']==b['stop']
            near(x['duration_s'],min(ceil_period(f),float(b['duration_s'])))
            assert float(x['peak_interp_N'])>=float(x['peak_grid_N'])
            # Comparison against a full-window extremum requires an early dominant peak.
            assert abs(float(x['peak_interp_N'])/float(b['peak_N'])-1)<num['peak_relative']
            assert abs(float(x['max_leg_force_interp_N'])/leg_peak(b)-1)<num['peak_relative']
            for k in ('stroke_min_m','stroke_max_m','gear_max_m'):
                assert abs(float(x[k])-float(b[k]))<num['travel_m']
            if b['kind']=='C':
                assert (float(x['min_mount_N'])<0)==(float(a['min_mount_N'])<0)==(float(b['min_mount_N'])<0)


def ceil_period(f):
    return main.ceil(.8*f)/f


def leg_peak(row):
    return max(float(row[f'N{i}_max_N']) for i in range(1,5))


def assemble(folder,inputs,extra):
    runs,events,early=defaultdict(list),defaultdict(list),defaultdict(list)
    gates={}
    for path in (folder,folder/'additional'):
        for x in read(path/'runs.csv'):
            runs[x['run']].append(x)
        for e in read(path/'events.csv'):
            events[e['run']].append(e)
        for g in read(path/'refinement.csv'):
            if g['final']=='True':
                assert g['run'] not in gates
                gates[g['run']]=g
    for e in read(folder/'early.csv'):
        early[e['run']].append(e)
    tasks=main.jobs()+transfer.jobs(extra)
    expected={tag(group,f,d,k) for group,f,d in tasks for k in 'BC'}
    assert len(expected)==368 and expected==runs.keys()==gates.keys()==events.keys()==early.keys()
    data={}
    for group,f,d in tasks:
        for k in 'BC':
            key=tag(group,f,d,k)
            series=runs[key]
            b=series[-1]
            assert (b['family'],float(b['f_Hz']),int(b['phase_deg']),b['kind'])==(group,f,d,k)
            check_run(series,gates[key],events[key],early[key],inputs[group,f])
            data[key]=(series,gates[key],early[key])
    verify_reference(folder,data)
    traces=defaultdict(list)
    with gzip.open(folder/'traces.csv.gz','rt') as fh:
        for sample in csv.DictReader(fh):
            near(sample['az_m_s2'],float(sample['F1_N'])/model.m-model.g)
            traces[sample['run']].append(sample)
    assert traces.keys()=={tag(g,f,d,k) for g,f,d in main.jobs() if d in plan['trace_phase_deg'] for k in 'BC'}
    for key,samples in traces.items():
        b=runs[key][-1]
        near(samples[0]['elapsed_s'],0)
        near(samples[-1]['elapsed_s'],min(plan['trace_s'],float(b['duration_s'])))
        if float(b['peak_s'])<=plan['trace_s']:
            near(max(float(x['F1_N']) for x in samples),b['peak_N'])
    return data


def verify_reference(folder,data):
    checks=read(folder/'regression.csv')
    assert len(checks)==32 and max(float(x['peak_difference_N']) for x in checks)<1e-6
    prior={(r['run'],float(r['step_s'])):r for r in read(base/'runs.csv')}
    for d in phases:
        for k in 'BC':
            name=f"{'B' if k=='B' else plan['mount']}_P{d:03d}"
            for r in data[tag('R',f0,d,k)][0][:2]:
                prev=prior[name,float(r['step_s'])]
                for col in ('peak_N','first_N','contact_s','stroke_max_m','recontacts','closing_m_s'):
                    near(r[col],prev[col])


def pairs(data,extra):
    rows={}
    for g,f,d in main.jobs()+transfer.jobs(extra):
        ref=tag(g,f,d,'B')
        test=tag(g,f,d,'C')
        bs,bgate,be=data[ref]
        cs,cgate,ce=data[test]
        assert bgate['outcome']==cgate['outcome']=='complete'
        assert len(bs)==len(cs)==2
        assert [x['step_s'] for x in bs]==[x['step_s'] for x in cs]
        b,c=bs[-1],cs[-1]
        ratio=lambda x,y,key:float(y[key])/float(x[key])
        first=ratio(b,c,'first_N')
        whole=ratio(b,c,'peak_N')
        direction=batch.label(whole)
        for x,y in zip(bs,cs):
            assert batch.label(ratio(x,y,'peak_N'))==direction
            assert batch.label(ratio(x,y,'first_N'))==batch.label(first)
        for x,y in zip(be,ce):
            assert batch.label(ratio(x,y,'peak_interp_N'))==direction
            for row,early in [(b,x),(c,y)]:
                assert 0<float(early['peak_interp_s'])<float(row['first_end_s'])
                assert abs(float(early['peak_interp_s'])-float(row['peak_s']))<float(row['step_s'])
        item=dict(family=g,f_Hz=f,phase_deg=d,B=ref,C=test,eta_first=first,eta_whole=whole,
                  reduction_pct=100*(1-whole),first_label=batch.label(first),whole_label=direction,
                  reversal=batch.label(first)!=direction,
                  level3_pct=100*(1-ratio(be[0],ce[0],'peak_interp_N')),
                  level4_pct=100*(1-ratio(be[1],ce[1],'peak_interp_N')))
        for name,row,early in [('B',b,be),('C',c,ce)]:
            for key in ('first_feet','closing_m_s','peak_N','later_N','peak_episode','recontacts','az_max_m_s2'):
                item[name+'_'+key]=row[key]
            item[name+'_leg_N']=leg_peak(row)
            item[name+'_gear_mm']=1000*float(row['gear_max_m'])
            for i,e in enumerate(early,3):
                item[f'{name}_peak{i}_N']=e['peak_interp_N']
                item[f'{name}_leg{i}_interp_N']=e['max_leg_force_interp_N']
        item.update(min_mm=1000*float(c['stroke_min_m']),max_mm=1000*float(c['stroke_max_m']),
                    clearance_mm=1000*float(c['min_clearance_m']),min_mount_N=c['min_mount_N'])
        rows[g,f,d]=item
    assert len(rows)==184
    return rows


def study(folder,inputs,rows):
    def paired(g,f,d):
        return rows['M' if g=='H' and f==f0 else g,f,d]
    starts=defaultdict(list)
    for source in (folder,folder/'additional'):
        for e in read(source/'events.csv'):
            if len(starts[e['run']])<4:
                assert e['event']=='strike'
                starts[e['run']].append(float(e['elapsed_s']))
    summary,pitch,matched=[],[],[]
    for g,f in sorted(inputs):
        group=[paired(g,f,d) for d in phases]
        rec=dict(family=g,f_Hz=f,source_family=group[0]['family'],base_mm=inputs[g,f]['base_mm'],
                 base_speed_mm_s=inputs[g,f]['base_speed_mm_s'],pitch_mrad=inputs[g,f]['pitch_mrad'],
                 pairs=len(group),lower=sum(r['whole_label']=='lower' for r in group),
                 later_dominant=sum(r['B_peak_episode']!='1' or r['C_peak_episode']!='1' for r in group),
                 reversal=sum(r['reversal'] for r in group))
        for col in ['B_peak_N','C_peak_N','reduction_pct','C_az_max_m_s2','max_mm','C_gear_mm','min_mount_N']:
            for fn in (min,max):
                x=fn(group,key=lambda row:float(row[col]))
                rec[fn.__name__+'_'+col]=x[col]
                if col=='reduction_pct':
                    rec[fn.__name__+'_phase_deg']=x['phase_deg']
        summary.append(rec)
        if g=='H':
            continue
        for x in group:
            d=x['phase_deg']
            y=paired('H',f,d) if g=='R' else paired('M',f0,d)
            delta=dict(f_Hz=f,phase_deg=d,test=x['C'],reference=y['C'])
            for col in ['reduction_pct','level3_pct','level4_pct','max_mm']:
                delta['delta_'+col.replace('_pct','_pp')]=float(x[col])-float(y[col])
            for k in 'BC':
                for key in ('peak_N','peak3_N','peak4_N','leg3_interp_N','leg4_interp_N','recontacts'):
                    col=k+'_'+key
                    delta['delta_'+col]=float(x[col])-float(y[col])
                delta[k+'_first_feet']=x[k+'_first_feet']
                delta[k+'_strike_span_us']=1e6*max(starts[x[k]])
                if g=='R':
                    assert delta[k+'_strike_span_us']>0 and max(starts[y[k]])==0
            (pitch if g=='R' else matched).append(delta)
    assert len(summary)==24 and len(pitch)==len(matched)==64
    return dict(pairs=list(rows.values()),summary=summary,pitch=pitch,matched=matched)


def audit(folder,output):
    inputs,extra=design(folder)
    data=assemble(folder,inputs,extra)
    results=study(folder,inputs,pairs(data,extra))
    for name,rows in results.items():
        write_table(output/(name+'.csv'),rows)
    print('Accepted histories',len(data),'distinct pairs',len(results['pairs']))
    print('Whole-peak comparison',Counter(x['whole_label'] for x in results['pairs']))
    print('8 s recurrence',Counter((r[-1]['kind'],r[-1]['early_repeat']) for r,g,e in data.values()))
    for k in ('event_change_s','load_change','travel_change_m'):
        print(k,max(float(g[k]) for r,g,e in data.values()))
    for k in ('peak_interp_N','max_leg_force_interp_N','stroke_max_m','min_mount_N'):
        print('Level 3 to 4',k,max(abs(float(e[0][k])-float(e[1][k])) for r,g,e in data.values() if e[0][k]))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    audit(args.folder,args.output)
