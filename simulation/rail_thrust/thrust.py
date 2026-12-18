"""H033. Compare prescribed thrust profiles on the zero-roll rail reference."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import cmath
import csv
import gzip
import io
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'simulation/rail_roll'))
import roll
from roll import m,metrics,read,near,write_table,digest,label,num,phases
CONFIG=HERE.parents[1]/'config/rail_thrust/thrust.json'
cfg=json.loads(CONFIG.read_text())
weight=m.m*m.g
period=1/m.freq
steps=cfg['steps_s']
ref=ROOT/cfg['reference']


def jobs():
    settings=[(mode,d,0) for mode in ('touch','clock') for d in cfg['ramp_ms']]
    settings.extend(('clock',0,t) for t in cfg['shared_offsets_ms'])
    settings.extend(('hold',d,0) for d in cfg['ramp_ms'] if d)
    return [(*s,p) for s in settings for p in phases]


def tag(job,k):
    mode,d,t,phase=job
    return f'{k}_{mode}_D{d:g}_S{t:+g}_P{phase:03d}'


def integrals(x,D):
    if x<=0:
        return 0.,0.
    if x<D:
        return x*x/(2*D),x**3/(6*D)
    return x-D/2,x*x/2-D*x/2+D*D/6


class Landing(m.Landing):
    def __init__(self,job,k):
        mode,scale,offset,phase=job
        super().__init__(k,phase=phase,speed=cfg['descent_m_s'])
        self.job=job
        self.mode=mode
        self.duration=0. if mode=='hold' else scale/1000
        self.begin=offset/1000
        self.wr=0.
        self.branch=0
        self.planes=[self.base-self.stroke+x*self.pitch for x,y in m.feet]
        self.bound=m.w*max(map(abs,self.planes))
        assert self.bound<self.speed
        roots=[m.zero(lambda t:self.free(t)[0]-(z*cmath.exp(1j*m.w*t)).real,-.1,.1) for z in self.planes]
        self.tc=min(roots)
        self.initial=[i for i,r in enumerate(roots) if r-self.tc<=num['tie_s']]
        if mode!='clock':
            self.begin=self.tc+(scale/2000 if mode=='hold' else 0.)
        self.end=self.begin+self.duration
        self.knots=sorted(set(t for t in (self.begin,self.end) if t>self.tc+1e-13))
        assert self.end-self.tc<period

    def free(self,t):
        I,J=integrals(t-self.begin,self.duration) if self.mode=='clock' else (0.,0.)
        return -self.speed*t-m.g*J,-self.speed-m.g*I

    def approach(self):
        z,v=self.free(self.tc)
        s=self.stroke*cmath.exp(1j*m.w*self.tc)
        return self.tc,(m.h+z,0.,0.,s.real,v,0.,0.,-m.w*s.imag),self.initial

    def phase_at(self,t):
        return 1 if t<self.begin else (2 if t<self.end else 0)

    def thrust(self,t,branch):
        if branch==2:
            return weight*min(1.,max(0.,(self.end-t)/self.duration))
        return weight if branch==1 else 0.

    def evaluate(self,t,u,details=False):
        raw=super().evaluate(t,u,details)
        if not self.branch:
            return raw
        T=self.thrust(t,self.branch)
        a=raw.rhs if details else raw
        rhs=(*a[:4],a[4]+T/m.m,*a[5:])
        return raw._replace(rhs=rhs,power=raw.power+T*u[4]) if details else rhs


def window(case,dt,length,depth):
    """March to a grid node after thrust is zero. Keep one-sided knot records."""
    tc,u,ini=case.approach()
    case.branch=case.phase_at(tc)
    p=case.evaluate(tc,u,True)
    hist=[p]
    boundaries=[]
    work=error=impulse=rotor=0.
    cuts=list(case.knots)
    n=round(length/dt)
    near(n*dt,length)
    for i in range(1,n+1):
        stop=tc+i*dt
        while True:
            hit=bool(cuts and cuts[0]<=stop+1e-13)
            t=cuts.pop(0) if hit else stop
            if hit and abs(t-stop)<1e-13:
                t=stop
            h=t-p.t
            assert h>0
            q=m.advance(case,p,h,depth)
            assert not q.clamped and min(q.gaps)>-m.limit and -case.extension<q.u[3]<case.compression
            if case.branch:
                left=case.thrust(p.t,case.branch)
                right=case.thrust(q.t,case.branch)
                impulse+=.5*h*(left+right)
                rotor+=.5*h*(left*p.u[4]+right*q.u[4])
            work+=.5*h*(p.power+q.power)
            error=max(error,abs(q.energy-hist[0].energy-work))
            p=q
            if hit:
                # Re-evaluate the same state on the outgoing branch.
                case.branch=case.phase_at(t+2e-13)
                p=case.evaluate(t,q.u,True)
                boundaries.extend((q,p))
            if t==stop:
                break
        hist.append(p)
    assert not cuts and case.branch==0
    return hist,boundaries,dict(impulse_Ns=impulse,thrust_work_J=rotor,early_error_J=error)


@contextmanager
def tail_clock():
    # The inherited driver uses a period buffer and a separate capture length.
    old=roll.period,roll.cfg['event_window_s']
    try:
        roll.period=period
        roll.cfg['event_window_s']=cfg['tail_capture_s']
        yield
    finally:
        roll.period,roll.cfg['event_window_s']=old


class Restart:
    def __init__(self,case,last):
        self.__dict__.update(vars(case))
        self.last=last
        self.isolated=case.isolated

    def approach(self):
        return self.last.t,self.last.u,[]


def grid(exe,job,k,dt,cycles):
    mode,d,shift,phase=job
    case=Landing(job,k)
    pre=cfg['handoff_cycles']
    hist,breaks,w=window(case,dt,pre*period,num['switch_bisections'])
    with tail_clock():
        tail,q,_=roll.integrate(exe,Restart(case,hist[-1]),dt,cycles-pre)
    near(hist[-1].force,tail[0].force)
    near(hist[-1].energy,tail[0].energy)
    hist.extend(tail[1:])
    assert q['late_gap_m']<-.0001 and -q['late_gap_m']>dt*q['late_rate_m_s'],(job,k,q['late_gap_m'])
    events,flights,issues=metrics.crossings(case,hist,case.initial)
    start=hist[0]
    tc=start.t
    assert flights and events[0]['elapsed_s']==0
    end=flights[0][0]
    points=hist+breaks
    peak=max(points,key=lambda p:p.force)
    acc=max(points,key=lambda p:p.rhs[4])
    assert peak.force>=q['peak_N'] and acc.rhs[4]>=q['peak_N']/m.m-m.g
    first=max(p.force for p in points if p.t-tc<=end)
    later=max(q['late_N'],max(p.force for p in points if p.t-tc>=flights[0][1]))
    near(max(first,later),peak.force)
    cycle=next(i for i in range(1,len(hist)-1) if hist[i-1].compression>hist[i].compression<=hist[i+1].compression)
    energy=(w['early_error_J']+q['error_J'])/(.5*m.m*start.u[4]**2)
    if energy>num['balance_relative']:
        issues.add('energy')
    if (max(q['dq1_m'],q['dq2_m'])>num['repeat_m'] or max(q['dv1_m_s'],q['dv2_m_s'])>num['repeat_m_s']
            or q['tail_gap_m']>=0):
        issues.add('timeout')
    low=min(min(p.u[3] for p in points),q['stroke_min_m'])
    high=max(max(p.u[3] for p in points),q['stroke_max_m'])
    gear=max(-min(min(p.gaps) for p in points),q['gear_max_m'])
    reaction=min(q['reaction_N'],min(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] for p in points)) if case.isolated else None
    thrust_at_acc=m.m*(acc.rhs[4]+m.g)-acc.force
    row=dict(run=tag(job,k),kind=k,program=mode,scale_ms=d,clock_shift_ms=shift,base_deg=phase,
             step_s=dt,duration_s=cycles*period,contact_s=tc,contact_deg=(phase+360*m.freq*tc)%360,
             trigger_s=case.begin,off_s=case.end,off_after_touch_ms=1000*(case.end-tc),
             first_feet=''.join(str(i+1) for i in case.initial),approach_bound_m_s=case.bound,
             descent_at_touch_m_s=-start.u[4],closing_m_s=max(-start.rates[i] for i in case.initial),
             thrust_at_touch_N=case.thrust(tc,case.phase_at(tc)),**w,
             first_end_s=end,first_N=first,cycle_N=max(p.force for p in hist[:cycle+1]),
             peak_N=peak.force,peak_s=peak.t-tc,peak_episode=1+sum(b<=peak.t-tc for a,b in flights),
             later_N=later,recontacts=len(flights),first_return_s=flights[0][1],
             az_max_m_s2=acc.rhs[4],az_time_s=acc.t-tc,force_at_az_N=acc.force,thrust_at_az_N=thrust_at_acc,
             stroke_min_m=low,stroke_max_m=high,gear_max_m=gear,min_mount_N=reaction,
             late_gap_m=q['late_gap_m'],late_peak_N=q['late_N'],tail_error_J=q['error_J'],energy_error=energy,
             repeat_m=max(q['dq1_m'],q['dq2_m']),repeat_m_s=max(q['dv1_m_s'],q['dv2_m_s']),
             status=','.join(sorted(issues)) or 'resolved')
    for i in range(4):
        row[f'N{i+1}_max_N']=max(p.loads[i] for p in points)
        assert row[f'N{i+1}_max_N']>q['late_leg_N']
    trace=[]
    if phase in cfg['trace_phase_deg']:
        for p in hist[:round(cfg['trace_s']/dt)+1]:
            trace.append((p.t-tc,p.force,case.thrust(p.t,case.phase_at(p.t+1e-13)),
                          p.rhs[4],p.u[3],min(p.gaps)))
    return row,events,trace


def preflight():
    assert ROOT/cfg['pilot']==m.CONFIG and cfg['mount']==roll.cfg['mount']
    roll.verify_inputs()
    for path,sha in json.loads((ref.parent/'inputs.json').read_text())['sha256'].items():
        assert digest(ROOT/path)==sha,path
    near(period,.8)
    near(m.m,2.35)
    near(m.mp,4.70)
    assert len(jobs())==len(set(jobs()))==168
    assert all(steps[j]==2*steps[j+1] for j in range(len(steps)-1))
    for d in phases:
        for k in 'BC':
            a,u,i=m.Landing(k,d).approach()
            for mode in ('touch','hold'):
                b,v,j=Landing((mode,80,0,d),k).approach()
                near(a,b,1e-13)
                assert i==j
                for x,y in zip(u,v):
                    near(x,y,1e-13)


def solve(arg):
    exe,job=arg
    records=[]
    gates=[]
    for cycles in cfg['cycles']:
        prior={}
        for dt in steps:
            final={}
            timeout=False
            for k in 'BC':
                r,e,t=grid(exe,job,k,dt,cycles)
                records.append(r)
                timeout |= 'timeout' in r['status']
                if k in prior:
                    gate=metrics.refinement(prior[k][:2],(r,e))
                    acc_change=abs(prior[k][0]['az_max_m_s2']/r['az_max_m_s2']-1)
                    gate['passed'] &= acc_change<=num['peak_relative']
                    gates.append(dict(run=r['run'],from_s=dt*2,to_s=dt,duration_s=r['duration_s'],
                                      az_change=acc_change,**gate))
                final[k]=r,e,t
            if prior and (timeout or all(x['passed'] for x in gates[-2:])):
                break
            prior=final
        if not timeout:
            break
    for r in records:
        r['retained']=r is final[r['kind']][0]
    for g in gates:
        g['final']=g is gates[-1] or g is gates[-2]
    events=[dict(run=r['run'],**item) for r,ev,tr in final.values() for item in ev]
    traces=[(r['run'],line) for r,ev,tr in final.values() for line in tr]
    return records,gates,events,traces


def regression(rows):
    old={(r['run'],float(r['step_s'])):r for r in read(ref)}
    checks=[]
    for r in rows:
        if r['program']!='touch' or r['scale_ms'] or r['step_s'] not in steps[:2]:
            continue
        name=roll.tag((r['base_deg'],0,0,0),r['kind'])
        x=old[name,r['step_s']]
        assert x['first_feet']==r['first_feet'] and int(x['recontacts'])==r['recontacts']
        for key in ('contact_s','closing_m_s','peak_N','first_N','later_N','gear_max_m',
                    'stroke_min_m','stroke_max_m','az_max_m_s2',*(f'N{i}_max_N' for i in range(1,5))):
            near(x[key],r[key],1e-8)
        checks.append(dict(run=r['run'],prior=name,step_s=r['step_s'],
                           peak_error_N=abs(r['peak_N']-float(x['peak_N']))))
    assert len(checks)==32
    return checks


def build(folder):
    # H032 counted zero in the stroke envelope. H033 reports signed extrema
    # since actual contact, including when the entire tail is compressed.
    old=(Path(roll.__file__).parent/'integrate.cpp').read_text()
    seed='strokeLow=0,strokeHigh=0'
    assert old.count(seed)==1
    source=Path(folder)/'tail.cpp'
    source.write_text(old.replace(seed,'strokeLow=p.u[3],strokeHigh=p.u[3]'))
    exe=Path(folder)/'tail'
    subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-Wall','-Wextra',
                    str(source),'-o',str(exe)],check=True)
    return exe


def run(folder,workers):
    preflight()
    folder.mkdir(exist_ok=False,parents=True)
    files=[Path(__file__),CONFIG,ref,ref.parent/'inputs.json']
    meta=dict(python=platform.python_version(),
              compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
              sha256={str(p.resolve().relative_to(ROOT)):digest(p) for p in files})
    (folder/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    rows,gates,events=[],[],[]
    with TemporaryDirectory() as tmp:
        exe=build(tmp)
        with ProcessPoolExecutor(max_workers=workers) as pool, gzip.GzipFile(
                filename=str(folder/'traces.csv.gz'),mode='xb',mtime=0) as binary:
            with io.TextIOWrapper(binary,newline='') as txt:
                writer=csv.writer(txt)
                writer.writerow(['run','elapsed_s','force_N','thrust_N','az_m_s2','stroke_m','min_gap_m'])
                for i,(rs,gs,es,tr) in enumerate(pool.map(solve,[(exe,j) for j in jobs()]),1):
                    rows.extend(rs)
                    gates.extend(gs)
                    events.extend(es)
                    for n,line in tr:
                        writer.writerow((n,*(format(x,'.12g') for x in line)))
                    if i==8:
                        write_table(folder/'regression.csv',regression(rows))
                    if i%8==0:
                        print(i,jobs()[i-1][:3],Counter(r['status'] for r in rows if r['retained']),
                              Counter(g['passed'] for g in gates if g['final']),flush=True)
    for stem,records in [('runs',rows),('refinement',gates),('events',events)]:
        write_table(folder/(stem+'.csv'),records)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
