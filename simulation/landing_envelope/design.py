"""Frozen envelope design and analytical free approach. SI except named fields."""
import cmath
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONF = ROOT / 'config/landing_envelope'
sys.path.insert(0, str(ROOT / 'docs/dynamics'))
import check_carriers

def read(f):
    return json.loads(f.read_text())

D, A, G = [read(CONF / (name + '.json')) for name in ('design','anchors','gates')]
SHIP = read(ROOT / G['ship'])
PILOT = read(ROOT / G['pilot'])
MOUNTS = ['C25D10','C25D25','C20D10','C20D50']
for r,d in itertools.product(D['reference_ratio'],D['damping_ratio']):
    code = 'C%02dD%02d' % (round(100*r),round(100*d))
    if code not in MOUNTS:
        MOUNTS.append(code)
BASES = D['regular_inputs']
Z, LT = check_carriers.gains(10,8)
assert PILOT['aircraft']['a_m']==.1191 and PILOT['aircraft']['mass_kg']==2.35
assert len(MOUNTS)==12 and D['classification_guard_percent']==.5

def key(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:18]

def record(base,V,ms,phi,mount,change='natural',mass=2.35,k=2500.,alpha=1/3,shape='linear'):
    assert (base=='stationary') == (phi is None)
    assert phi is None or 0<=phi<360
    assert mount in MOUNTS and 0<=ms<=200 and .04<=V<=1.5
    a=dict(base=base,V=float(V),ms=float(ms),phase=None if phi is None else float(phi),
           mass=float(mass),k=float(k),alpha=float(alpha),shape=shape)
    aid='a'+key(a)
    return dict(arrival_id=aid,pair_id='p'+key((aid,mount,change)),**a,mount=mount,change=change)

def modify(row,**changes):
    parts={k:v for k,v in row.items() if k in 'base V ms phase mount change mass k alpha shape'.split()}
    parts.update(changes)
    parts['phi']=parts.pop('phase')
    return record(**parts)

def matrix(bases,V,ms,angles,mounts):
    for b in bases:
        for v,t,p,h in itertools.product(V,ms,angles if b!='stationary' else [None],mounts):
            yield record(b,v,t,p,h)

def regular(probe=False):
    yield from matrix(BASES[1:] if probe else BASES,D['speed_m_s'],D['decay_ms'],
                      D['separate_probe_deg'] if probe else D['moving_phase_deg'],MOUNTS)

def pilot():
    for i,row in enumerate(matrix(A['pilot_bases'], A['pilot_V'], A['pilot_ms'],
                                 [A['pilot_phase']], [A['pilot_mount']])):
        name=next((z for z in ('L01','L02','L03','L04','L05')
                   if A[z]==[row['base'],row['V'],row['ms']]),'pilot%02d'%i)
        yield dict(row,label=name)

def anchors():
    for b in A['B01']:
        yield dict(record(b,1,0,None if b=='stationary' else 0,'C25D25'),label='B01_'+b)
    for b,p in itertools.product(A['B02'],range(0,360,45)):
        yield dict(record(b,1,0,p,'C25D25'),label=f'B02_{b}_{p:03}')
    for name in ['B03','B04']:
        yield dict(record('heave',1,0,A[name],'C25D10'),label=name)

def wave(base,phase):
    w=2*math.pi*1.25
    if base=='stationary':
        return 0.,0j,0j
    if base.startswith('rail'):
        b=.001*Z
        t=.001*LT/check_carriers.L
    elif base.startswith('vessel'):
        w=SHIP['omega_rad_s']
        amp=SHIP['incident_amplitude_m']
        b=-amp*cmath.rect(SHIP['down_m_per_m'],SHIP['down_phase_rad'])
        t=amp*cmath.rect(SHIP['pitch_rad_per_m'],SHIP['pitch_phase_rad'])
    else:
        assert base=='heave'
        b,t=.93/w,0j
    rot=cmath.rect(1,math.radians(phase)-cmath.phase(b))
    return w,b*rot,t*rot if base.endswith('pitch') else 0j

def clock(base):
    if base.startswith('vessel'):
        period=2*math.pi/SHIP['omega_rad_s']
        return 5*period,[period/i for i in G['vessel_steps']]
    return (40 if base=='heave' else 16),[v/1e6 for v in G['heave_dt_us' if base=='heave' else 'dt_us']]

def approach(row,side):
    b,V,ms,phi = [row[k] for k in ('base','V','ms','phase')]
    w,B,T=wave(b,phi)
    rigid=side=='r'
    change='natural' if rigid else row['change']
    mount=row['mount']
    mode=0 if rigid else 2 if change=='replay' else 1
    wp=2*math.pi*125/int(mount[1:3])
    K=4.7*wp**2 if mode else 0.
    C=2*4.7*wp*int(mount[4:])/100 if mode else 0.
    S=-4.7*w*w*B/(K-4.7*w*w+1j*w*C) if mode and change!='restart' else 0j
    if change.startswith('switch'):
        C=2*4.7*wp*int(change[6:])/100
    assert abs(S)<.02 and (not mode or row['mass']*9.81/K<.03)
    surfaces=[B-S+x*T for x in (.1191,-.1191,-.1191,.1191)]
    bound=max(map(abs,surfaces))
    span=bound/V+.001
    mono=V>w*bound
    def root(z):
        def gap(t):
            return -V*t-(z*cmath.exp(1j*w*t)).real
        lo,hi=-span,span
        # A nonmonotone diagnostic is bracketed between successive extrema.
        if not mono and w*abs(z)>=V:
            a=math.asin(V/(w*abs(z)))
            stops=sorted((q+2*math.pi*j-cmath.phase(z))/w for q in (a,math.pi-a)
                         for j in range(-math.ceil(w*span/math.pi)-2,math.ceil(w*span/math.pi)+3))
            for end in [x for x in stops if lo<x<hi]+[hi]:
                if gap(end)<=0:
                    hi=end
                    break
                lo=end
        for _ in range(56):
            mid=(lo+hi)/2
            if gap(mid)>0:
                lo=mid
            else:
                hi=mid
        return (lo+hi)/2
    front,rear=root(surfaces[0]),root(surfaces[1])
    tc=min(front,rear) if w else 0.
    h=cmath.exp(1j*w*tc)
    s0,sd0=(S*h).real,-w*(S*h).imag
    feet=''.join(str(i+1) for i,r in enumerate([front,rear,rear,front]) if r-tc<=1e-8)
    gaps=[-V*tc-(z*h).real for z in surfaces]
    qs=[V-w*(z*h).imag for z in surfaces]
    uid=('r'+row['arrival_id'][1:]) if rigid else ('c'+row['pair_id'][1:])
    args=[mode,row['mass'],row['k'],row['alpha'],K,C,w,B.real,B.imag,T.real,T.imag,tc,V,
          s0,sd0,ms/1000,int(row['shape']=='cosine')]
    return dict(run_id=uid,arrival_id=row['arrival_id'],mode=mode,K=K,C=C,
                actual_ratio=w/wp if w and mode else None,tc=tc,
                psi=(phi+math.degrees(w*tc))%360 if w else None,first_feet=feet,
                s0=s0,sd0=sd0,b0=(B*h).real,db0=-w*(B*h).imag,ddb0=-w*w*(B*h).real,
                theta0=(T*h).real,rate0=-w*(T*h).imag,monotone=mono,speed_bound=w*bound,
                **{'g'+str(i+1):v for i,v in enumerate(gaps)},
                **{'q'+str(i+1):v for i,v in enumerate(qs)},args=args)

def validate(row,a):
    assert row['pair_id']==modify(row)['pair_id'] and row['arrival_id']==a['arrival_id']
    assert a['args'][-2]==row['ms']*.001 or abs(a['args'][-2]-row['ms']*.001)<1e-15
    assert abs(min(a['g1'],a['g2']))<1e-11
    for i in range(1,5):
        x=.1191 if i in (1,4) else -.1191
        assert abs(a['g'+str(i)]-(-row['V']*a['tc']-a['b0']-x*a['theta0']+a['s0']))<1e-12
        assert abs(a['q'+str(i)]-(row['V']+a['db0']+x*a['rate0']-a['sd0']))<1e-12

def plan():
    rows=[dict(row,study=study) for study,probe in [('regular',False),('probe',True)] for row in regular(probe)]
    assert len(rows)==len({x['pair_id'] for x in rows})==48960
    assert len({x['arrival_id'] for x in rows if x['study']=='regular'})==3920
    assert sum(x['study']=='regular' for x in rows)==47040
    assert sum(x['phase'] is None for x in rows)==960
    return rows
