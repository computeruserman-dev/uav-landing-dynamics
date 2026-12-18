"""H032. Two roll frequencies paired with a fixed rail harmonic."""
import argparse
from collections import Counter
import cmath
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
from math import isclose, pi, radians
from pathlib import Path
import platform
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'simulation/rail_pilot'))
import model as m
import metrics
from run import write_table,label
CONFIG=ROOT/'config/rail_roll/roll.json'
cfg=json.loads(CONFIG.read_text())
num=m.num
phases=m.cases['base_phases_deg']
angles=m.cases['roll_phases_deg']
steps=cfg['initial_steps_s']
primary=cfg['primary_mrad']
period=cfg['common_s']
archive=ROOT/'data/rail_frequency'
keys='error_J dq1_m dq2_m dv1_m_s dv2_m_s tail_gap_m late_gap_m late_rate_m_s late_N late_leg_N peak_N leg_N gear_max_m stroke_min_m stroke_max_m reaction_N'.split()


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def near(a,b,atol=1e-9):
    assert isclose(float(a),float(b),rel_tol=1e-9,abs_tol=atol),(a,b)


def jobs(supplement=False):
    result=[] if supplement else [(d,0,0,0) for d in phases]
    for amp in (cfg['supplemental_mrad'] if supplement else [primary]):
        for f in cfg['roll_Hz']:
            for d in phases:
                result.extend((d,amp,f,psi) for psi in angles)
    return result


def tag(job,k):
    d,amp,f,psi=job
    return f'{k}_P{d:03d}_A{round(amp*1000):04d}_F{round(f*100):03d}_R{psi:03d}'


class Landing(m.Landing):
    def __init__(self,k,job):
        d,amp,f,psi=job
        super().__init__(k,phase=d)
        self.job=job
        self.roll=amp*.001*cmath.exp(1j*radians(psi))
        self.wr=2*pi*f
        self.planes=[self.base-self.stroke+x*self.pitch for x,y in m.feet]
        self.bound=max(m.w*abs(v)+self.wr*m.bf*abs(self.roll) for v in self.planes)
        assert self.bound<self.speed

    def approach(self):
        span=(max(map(abs,self.planes))+m.bf*abs(self.roll))/self.speed+.001
        def gap(t,v,y):
            return -self.speed*t-(v*cmath.exp(1j*m.w*t)).real+y*(self.roll*cmath.exp(1j*self.wr*t)).real
        roots=[m.zero(lambda t:gap(t,v,y),-span,span) for v,(x,y) in zip(self.planes,m.feet)]
        tc=min(roots)
        s=self.stroke*cmath.exp(1j*m.w*tc)
        state=(m.h-self.speed*tc,0.,0.,s.real,-self.speed,0.,0.,-m.w*s.imag)
        return tc,state,[i for i,r in enumerate(roots) if r-tc<=num['tie_s']]

    def evaluate(self,t,u,details=False):
        # Pilot uses real angle and -w times imaginary part for its rate.
        # Supply both from the separate clock during Hermite and Python checks.
        old=self.roll
        try:
            z=old*cmath.exp(1j*self.wr*t)
            self.roll=complex(z.real,z.imag*self.wr/m.w)*cmath.exp(-1j*m.w*t)
            return super().evaluate(t,u,details)
        finally:
            self.roll=old


def build(folder):
    exe=Path(folder)/'integrate'
    subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-Wall','-Wextra',
                    str(HERE/'integrate.cpp'),'-o',str(exe)],check=True)
    return exe


def integrate(exe,case,dt,periods,depth=num['switch_bisections']):
    tc,u,initial=case.approach()
    n=round(period/dt)
    keep=round(cfg['event_window_s']/dt)
    near(n*dt,period)
    near(keep*dt,cfg['event_window_s'])
    params=[m.m,m.g,m.a,m.bf,m.h,m.ix,m.iy,m.kg,case.alpha,m.mp,m.kp,case.cp,
            int(case.isolated),m.w,case.wr,case.base.real,case.base.imag,
            case.pitch.real,case.pitch.imag,case.roll.real,case.roll.imag,m.limit,
            case.extension,case.compression,tc,dt,n,periods,keep,depth,*u]
    process=subprocess.run([str(exe)],input=(' '.join(map(str,params))+'\n').encode(),
                           stdout=subprocess.PIPE,check=True)
    raw=memoryview(process.stdout)
    size=(keep+1)*33*8
    assert len(raw)==size+8*len(keys)
    checks=dict(zip(keys,struct.unpack('=16d',raw[size:])))
    hist=[m.Sample(tc+i*dt,r[:8],r[8:16],r[16:20],r[20:24],r[24:28],r[28],r[29],r[30],False,r[31],r[32])
          for i,r in enumerate(struct.iter_unpack('=33d',raw[:size]))]
    return hist,checks,initial


def estimate(hist,signal,dt):
    i=max(range(len(hist)),key=lambda j:signal(hist[j]))
    assert 0<i<len(hist)-1
    a,b,c=[signal(hist[j]) for j in (i-1,i,i+1)]
    offset=(a-c)/(2*(a-2*b+c))
    assert abs(offset)<=.500001 and a+c<2*b
    return b+.25*(c-a)*offset,dt*(i+offset)


def grid(exe,case,dt,periods):
    hist,q,initial=integrate(exe,case,dt,periods)
    events,flights,issues=metrics.crossings(case,hist,initial)
    start=hist[0]
    tc=start.t
    d,amp,f,psi=case.job
    assert q['late_gap_m']<-cfg['late_compression_guard_m']
    assert dt*q['late_rate_m_s']<-q['late_gap_m']
    assert flights and len(events)>=4 and all(e['event']=='strike' for e in events[:4])
    assert [i+1 for i in initial]==[e['foot'] for e in events[:len(initial)]]
    first_end=flights[0][0]
    top=max(hist,key=lambda p:p.force)
    near(top.force,q['peak_N'])
    near(min(p.u[3] for p in hist),q['stroke_min_m'])
    near(max(p.u[3] for p in hist),q['stroke_max_m'])
    near(-min(min(p.gaps) for p in hist),q['gear_max_m'])
    if case.isolated:
        near(min(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] for p in hist),q['reaction_N'])
    else:
        q['reaction_N']=None
    dq=max(q['dq1_m'],q['dq2_m'])
    dv=max(q['dv1_m_s'],q['dv2_m_s'])
    if dq>num['repeat_m'] or dv>num['repeat_m_s'] or q['tail_gap_m']>=0:
        issues.add('timeout')
    energy=q['error_J']/(.5*m.m*case.speed**2)
    if energy>num['balance_relative']:
        issues.add('energy')
    peak,t=estimate(hist,lambda p:p.force,dt)
    first=max(p.force for p in hist if p.t-tc<=first_end)
    later=max(q['late_N'],max(p.force for p in hist if p.t-tc>=flights[0][1]))
    near(max(first,later),q['peak_N'])
    row=dict(run=tag(case.job,case.kind),kind=case.kind,base_deg=d,roll_mrad=amp,roll_Hz=f,roll_deg=psi,
             step_s=dt,duration_s=period*periods,approach_bound_m_s=case.bound,
             contact_s=tc,actual_base_deg=(d+360*m.freq*tc)%360,
             actual_roll_deg=(psi+360*f*tc)%360 if amp else None,
             closing_m_s=max(-start.rates[i] for i in initial),first_feet=''.join(str(i+1) for i in initial),
             strike_span_us=1e6*events[3]['elapsed_s'],first_end_s=first_end,first_N=first,cycle_N=None,
             later_N=later,recontacts=len(flights),peak_s=top.t-tc,
             peak_episode=1+sum(end<=top.t-tc for start_t,end in flights),
             peak_interp_N=peak,peak_interp_s=t,az_max_m_s2=top.rhs[4],
             energy_error=energy,status=','.join(sorted(issues)) or 'resolved',**q)
    cycle=next(i for i in range(1,len(hist)-1) if hist[i-1].compression>hist[i].compression<=hist[i+1].compression)
    row['cycle_N']=max(p.force for p in hist[:cycle+1])
    for i in range(4):
        val,time=estimate(hist,lambda p:p.loads[i],dt)
        row[f'N{i+1}_max_N']=max(p.loads[i] for p in hist)
        row[f'N{i+1}_interp_N']=val
        row[f'N{i+1}_time_s']=time
        row[f'leg{i+1}_max_m']=-min(p.gaps[i] for p in hist)
    near(max(row[f'N{i+1}_max_N'] for i in range(4)),q['leg_N'])
    row['leg_interp_N']=max(row[f'N{i+1}_interp_N'] for i in range(4))
    row['leg_spread_N']=row['leg_interp_N']-min(row[f'N{i+1}_interp_N'] for i in range(4))
    row['min_flight_s']=min(b-a for a,b in flights)
    return row,events,hist


def solve(arg):
    exe,job=arg
    series={k:[] for k in 'BC'}
    checks=[]
    for periods in [cfg['periods'],cfg['periods']+1]:
        dt=steps[0]
        final={}
        while dt>=cfg['min_step_s']:
            timeout=False
            for k in 'BC':
                row,events,hist=grid(exe,Landing(k,job),dt,periods)
                timeout |= 'timeout' in row['status']
                if k in final:
                    gate=metrics.refinement(final[k],(row,events))
                    checks.append(dict(run=row['run'],from_s=dt*2,to_s=dt,duration_s=row['duration_s'],**gate))
                series[k].append(row)
                final[k]=row,events
            if len(checks)>=2 and checks[-1]['duration_s']==periods*period:
                if timeout or all(x['passed'] for x in checks[-2:]):
                    break
            dt/=2
        if not timeout:
            break
    assert len(checks)>=2
    for k in 'BC':
        for r in series[k]:
            r['retained']=r is final[k][0]
    for gate in checks:
        gate['final']=gate in checks[-2:]
    events=[dict(run=final[k][0]['run'],**e) for k in 'BC' for e in final[k][1]]
    return [r for k in 'BC' for r in series[k]],checks,events


def verify_inputs():
    assert ROOT/cfg['pilot']==m.CONFIG
    for item in (archive/'inputs.json',ROOT/'data/rail_pilot/inputs.json'):
        for path,expected in json.loads(item.read_text())['sha256'].items():
            assert digest(ROOT/path)==expected,path
    near(m.freq,cfg['heave_Hz'])
    near(m.rail['roll_peak_rad'],primary*.001)
    near(steps[0],num['fine_s'])
    near(steps[1],num['extra_s'])
    assert len(jobs())==72 and len(jobs(True))==128
    for f in cfg['roll_Hz']:
        near(f*period,round(f*period))
    for k in 'BC':
        for d in phases:
            for psi in angles:
                a=Landing(k,(d,primary,m.freq,psi))
                b=m.Landing(k,d,roll=psi)
                x,u,i=a.approach()
                y,v,j=b.approach()
                near(x,y,1.e-13)
                assert i==j
                for t in [x,x+.016,x+period]:
                    left=a.evaluate(t,u,True)
                    right=b.evaluate(t,v,True)
                    for l,r in zip((*left.rhs,left.power),(*right.rhs,right.power)):
                        near(l,r)


def regression(runs):
    prior={(r['run'],float(r['step_s'])):r for r in read(archive/'runs.csv')}
    old={(r['run'],float(r['step_s'])):r for r in read(ROOT/'data/rail_pilot/runs.csv') if r['planned_cycles']=='20'}
    checks=[]
    for r in runs:
        d,k,dt=r['base_deg'],r['kind'],r['step_s']
        if not r['roll_mrad'] and dt==steps[0]:
            name=f'R1250_{k}_P{d:03d}'
            ref=prior[name,dt]
        elif r['roll_Hz']==m.freq and r['roll_mrad']==primary and d==0 and dt in steps:
            name=f"{k}R{r['roll_deg']}"
            ref=old[name,dt]
        else:
            continue
        assert r['first_feet']==ref['first_feet'] and r['recontacts']==int(ref['recontacts'])
        for col in ['contact_s','closing_m_s','peak_N','first_N','gear_max_m','stroke_max_m','stroke_min_m',
                    *(f'N{i}_max_N' for i in range(1,5))]:
            near(r[col],ref[col],1.e-8)
        checks.append(dict(run=r['run'],source=name,step_s=dt,peak_error_N=abs(r['peak_N']-float(ref['peak_N']))))
    assert len(checks)==32
    return checks


def run(folder,workers):
    verify_inputs()
    folder.mkdir(parents=True,exist_ok=False)
    paths=[CONFIG,HERE/'roll.py',HERE/'integrate.cpp',archive/'inputs.json',archive/'runs.csv',
           ROOT/'data/rail_pilot/inputs.json',ROOT/'data/rail_pilot/runs.csv']
    meta=dict(python=platform.python_version(),
              compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
              sha256={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (folder/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    with TemporaryDirectory() as tmp:
        exe=build(tmp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for extra in (False,True):
                out=folder/'supplement' if extra else folder
                if extra:
                    out.mkdir()
                rows,checks,events=[],[],[]
                for i,(r,c,e) in enumerate(pool.map(solve,[(exe,j) for j in jobs(extra)]),1):
                    rows.extend(r)
                    checks.extend(c)
                    events.extend(e)
                    if i%8==0:
                        print('Supplement' if extra else 'Main',i,
                              Counter(x['status'] for x in rows if x['retained']),
                              Counter(x['passed'] for x in checks if x['final']),flush=True)
                for stem,items in [('runs',rows),('refinement',checks),('events',events)]:
                    write_table(out/(stem+'.csv'),items)
                if not extra:
                    write_table(folder/'regression.csv',regression(rows))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
