"""Independent symmetric equations and H025 interface regression tests."""
import math
import sys
from pathlib import Path
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar
from controls import batch, configure, m, metrics, mounts, write, fine, extra, medium, ROOT


def independent(passive):
    # Positive down, no carrier or thrust. No pilot contact or stepping code.
    def load(y):
        x,v,s,w = y
        return 10000*max(x-s,0)*max(1+(v-w)/3,0)

    omega = 10*math.pi
    def rhs(t,y):
        x,v,s,w = y
        f = load(y)
        return v,9.81-f/2.35,w,(f/4.7-omega**2*s-.5*omega*w if passive else 0.)
    path = solve_ivp(rhs,(0,.1),[0,1,0,0],method='DOP853',dense_output=True,
                     rtol=1e-11,atol=1e-13,max_step=.0002)
    assert path.success
    i = max(range(len(path.t)),key=lambda j:load(path.y[:,j]))
    peak = minimize_scalar(lambda t:-load(path.sol(t)),bounds=path.t[i-1:i+2:2],
                           method='bounded',options={'xatol':1e-12})
    assert peak.success
    return -peak.fun, peak.x


def checks():
    rows = []
    for name in ('A','D'):
        passive = name=='D'
        case = configure(m.Landing('C' if passive else 'B',roll=30),name,1.)
        s = m.m*m.g/m.kp if passive else 0.
        u = (m.h-s-m.m*m.g/(4*m.kg),0,0,s,0,0,0,0)
        p = case.evaluate(0,u,True)
        for _ in range(4000):
            p = case.step(p,fine)
            assert max(abs(x-y) for x,y in zip(u,p.u)) < 1e-11
            assert max(p.loads)-min(p.loads)<1e-12
            if passive:
                assert abs(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7]-(m.m+m.mp)*m.g)<1e-9
        force,t = independent(passive)
        hist,initial,stop = m.simulate(case,fine,1)
        top = max(hist,key=lambda p:p.force)
        assert not stop and abs(force-top.force)<.01 and abs(t-top.t)<fine
        assert all(max(q.loads)==min(q.loads) and max(map(abs,q.rhs[5:7]))<1e-12 for q in hist)
        rows.append(dict(kind=name,continuous_N=force,continuous_s=t,node_N=top.force,
                         node_s=top.t,delta_N=force-top.force))

    elastic = m.Landing('A',alpha=0)
    p = elastic.evaluate(0,elastic.approach()[1],True)
    while p.u[4]<0:
        old,p = p,elastic.step(p,fine)
    root = m.zero(lambda f:m.interpolate(elastic,old,p,f).u[4],0,1)
    peak = m.interpolate(elastic,old,p,root)
    exact = m.m*m.g+math.sqrt((m.m*m.g)**2+4*m.kg*m.m)
    assert abs(peak.force-exact)<1e-5 and abs(-peak.gaps[0]-exact/10000)<1e-9
    print('Elastic N, mm',peak.force,-peak.gaps[0]*1000)
    cases = []
    for sign in (-1,1):
        p = elastic.evaluate(0,(m.h+.0015,sign*.01,-.01,0,0,0,0,0),True)
        assert sum(n>0 for n in p.loads)==1
        i = p.loads.index(p.force)
        x,y = m.feet[i]
        assert abs(m.ix*p.rhs[5]+y*p.force)<1e-12 and abs(m.iy*p.rhs[6]-x*p.force)<1e-12
        cases.append(elastic.step(p,fine))
    assert abs(cases[0].u[5]+cases[1].u[5])<1e-12 and cases[0].u[5]!=0

    for k in 'BC':
        h0,h1 = [m.simulate(m.Landing(k,phase),fine,1) for phase in (0,360)]
        assert h0[1:]==h1[1:]
        assert max(abs(p.force-q.force)+abs(p.u[3]-q.u[3]) for p,q in zip(h0[0],h1[0]))<1e-9
        ev = [metrics.crossings(m.Landing(k,phase),h[0],h[1])[0] for phase,h in ((0,h0),(360,h1))]
        assert metrics.sequence(ev[0])==metrics.sequence(ev[1]) or (
            len(ev[0])==len(ev[1]) and all(a['event']==b['event'] and a['foot']==b['foot']
            and abs(a['elapsed_s']-b['elapsed_s'])<1e-9 for a,b in zip(*ev)))

    with batch.bound_mount(mounts['C25D10'],270) as case:
        case.speed = 1.5
        flights = []
        for dt in (medium,fine,extra,extra/2):
            hist,initial,stop = m.simulate(case,dt,1)
            _,f,w = metrics.crossings(case,hist,initial)
            flights.append(len(f))
            if dt<=fine:
                assert not w and abs(min(b-a for a,b in f)-.00024125)<2e-8
        print('First-period flights',flights)
        assert flights[0]+1==flights[1]==flights[2]==flights[3]
    params = dict(r=.40,zeta=.1,pad_kg=4.7,K_N_m=4.7*(m.w/.4)**2,
                  C_N_s_m=.2*4.7*m.w/.4)
    data = batch.read(ROOT/'data/rail_travel/runs.csv')
    # The initial sample is not the phasor magnitude. Use the static screen.
    params['empty_peak_mm'] = float(next(r['empty_peak_mm'] for r in batch.read(batch.screen)
                                        if float(r['mu'])==.5 and float(r['r'])==.4 and float(r['zeta'])==.1))
    with batch.bound_mount(params,0) as case:
        for dt in (medium,fine):
            hist,_,reason = m.simulate(case,dt,20)
            target = next(r for r in data if r['run']=='C40D10_P000' and float(r['step_s'])==dt)
            assert reason==target['stop']=='compression'
            assert abs(hist[-1].t-hist[0].t-float(target['duration_s']))<1e-10
    return rows


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    write(Path(sys.argv[1]), checks())
