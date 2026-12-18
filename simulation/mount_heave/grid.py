"""H039. Matched rigid and passive heave experiments at fixed pad mass."""
import argparse
import cmath
from concurrent.futures import ThreadPoolExecutor
import csv
from functools import lru_cache
import hashlib
import json
from math import pi, radians, degrees, cos
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'simulation/rail_pilot'))
import model as m
CONFIG = ROOT/'config/mount_heave/grid.json'
cfg = json.loads(CONFIG.read_text())
num = m.num
w = 2*pi*cfg['frequency_Hz']
v = m.cases['descent_m_s']
keys = ('stop uncertain elapsed_s error_J dq_m dv_m_s tail_gap_m first_N first_s cycle_N '
        'peak_N peak_s episode later_N gear_m min_m max_m stroke_peak_s reaction_N '
        'end_stroke_m end_rate_m_s end_load_N').split()


def write(path,rows):
    with path.open('x',newline='') as stream:
        out = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(path, parent=None):
    """Use reviewed bytes by hash, including when the prior branch is unavailable locally."""
    if parent:
        data = (parent/path).read_bytes()
    elif (ROOT/path).is_file() and digest(ROOT/path)==cfg['sources'][path]:
        data = (ROOT/path).read_bytes()
    else:
        data = subprocess.check_output(['git','show',cfg['source_commit']+':'+path],cwd=ROOT)
    if hashlib.sha256(data).hexdigest()!=cfg['sources'][path]:
        raise ValueError('H038 source mismatch: '+path)
    return data


def mount(r,zeta):
    stiffness = m.mp*(w/r)**2
    damping = 2*zeta*m.mp*w/r
    h = (1+2j*zeta*r)/(1-r*r+2j*zeta*r)
    return stiffness,damping,h


def screen(r,zeta,u):
    k,c,h = mount(r,zeta)
    stroke = u/w*abs(1-h)
    q = u*abs(h)/v
    reasons = []
    if m.m*m.g/k>=m.pad['compression_m'] or m.m*m.g/(4*m.kg)>=m.limit:
        reasons.append('static')
    if stroke>=min(m.pad['compression_m'],m.pad['extension_m']):
        reasons.append('stroke')
    if max(u/v,q)>=1:
        reasons.append('approach')
    return dict(r=r,zeta=zeta,speed_m_s=u,K_N_m=k,c_N_s_m=c,preload_m=m.mp*m.g/k,
                static_m=m.m*m.g/k,free_m=stroke,q=q,lag_deg=-degrees(cmath.phase(h)),
                status='+'.join(reasons) or 'admit')


def design():
    settings, jobs = [], []
    for r in cfg['r']:
        for z in cfg['zeta']:
            h = mount(r,z)[2]
            for u in cfg['common_m_s']+[v*cfg['q']/abs(h)]:
                common = u in cfg['common_m_s']
                row = screen(r,z,u)
                settings.append(dict(group='fixed' if common else 'slow',**row))
                if row['status']!='admit':
                    continue
                if common:
                    for d in range(0,360,cfg['phase_step_deg']):
                        jobs.append(('main',r,z,u,d))
                    for d in cfg['extra_common_deg']:
                        jobs.append(('target',r,z,u,d))
                else:
                    for angle in cfg['surface_angles_deg']:
                        t = radians(angle)
                        d = degrees(t+row['q']*cos(t)-cmath.phase(h))
                        jobs.append(('slow',r,z,u,d))
    return settings,jobs


def initial(u,d,h):
    base = cmath.rect(u/w,radians(d))
    surface = base*h
    assert w*abs(surface)<v
    span = abs(surface)/v+.001
    t = m.zero(lambda t:-v*t-(surface*cmath.exp(1j*w*t)).real,-span,span)
    rot = cmath.exp(1j*w*t)
    s = (base-surface)*rot
    closing = v-w*(surface*rot).imag
    assert abs(-v*t-(surface*rot).real)<1e-12 and closing>0
    return t,closing,[-v*t,-v,s.real,-w*s.imag]


@lru_cache(maxsize=None)
def run(exe,r,z,u,d,level,horizon):
    passive = bool(r)
    k,c,h = mount(r,z) if passive else (m.kp,2*m.pad['zeta']*m.mp*m.wp,1)
    tc,closing,state = initial(u,d,h)
    n = cfg['steps_per_cycle'][level-1]
    dt = 2*pi/(w*n)
    args = [m.m,m.g,4*m.kg,m.ac['alpha_s_m'],m.mp,k,c,m.limit,m.pad['extension_m'],
            m.pad['compression_m'],w,u,radians(d),int(passive),tc,dt,n,
            cfg['cycles']*horizon,num['switch_bisections'],num['open_m'],*state]
    data = subprocess.check_output([str(exe)],input=' '.join(map(str,args)),text=True)
    floats = list(map(float,data.split()))
    a = dict(zip(keys,floats))
    events = floats[len(keys):]
    stop = ('','gear','compression','extension')[int(a['stop'])]
    status = 'stop' if stop else 'complete'
    if stop:
        a['dq_m']=a['dv_m_s']=a['tail_gap_m']=None
    elif a['dq_m']>num['repeat_m'] or a['dv_m_s']>num['repeat_m_s'] or a['tail_gap_m']>=0:
        status = 'timeout'
    if a['uncertain'] or a['error_J']>num['balance_relative']*.5*m.m*v*v:
        status = 'unresolved'
    if not passive:
        a['reaction_N']=a['stroke_peak_s']=None
    a.update(stop=stop,status=status,returns=len(events)//2,
             switches_s='|'.join(map(str,events)),az_m_s2=a['peak_N']/m.m-m.g,foot_N=a['peak_N']/4)
    return dict(kind='C' if passive else 'B',r=r or None,zeta=z or None,speed_m_s=u,phase_deg=d,
                level=level,horizon=horizon,step_s=dt,contact_s=tc,closing_m_s=closing,
                surface_deg=(d+degrees(w*tc+cmath.phase(h)))%360,**a)


def gate(a,b):
    x,y = [[float(t) for t in row['switches_s'].split('|') if t] for row in (a,b)]
    same = len(x)==len(y) and a['episode']==b['episode'] and a['stop']==b['stop']
    change = max([abs(a['elapsed_s']-b['elapsed_s'])]+[abs(i-j) for i,j in zip(x,y)])
    force = max(abs(a[k]/b[k]-1) for k in ('cycle_N','first_N','peak_N'))
    travel = max(abs(a[k]-b[k]) for k in ('gear_m','max_m','min_m'))
    ok = (same and a['status']==b['status'] and b['status'] in ('complete','stop')
          and change<=num['event_s'] and force<=num['peak_relative'] and travel<=num['travel_m'])
    return dict(same=same,time_s=change,load_relative=force,travel_m=travel,passed=ok)


def solve(args):
    exe,job = args
    stage,r,z,u,d = job
    attempts = []
    start = 1 if stage=='main' else 2
    for horizon in (1,2):
        prev = None
        for level in range(start,len(cfg['steps_per_cycle'])+1):
            pair = [run(exe,0,0,u,d,level,horizon),run(exe,r,z,u,d,level,horizon)]
            attempts.append(pair)
            if prev:
                if all(gate(a,b)['passed'] for a,b in zip(prev,pair)):
                    return attempts
                if any(a['status']=='timeout' for a in pair):
                    break
            prev = pair
        if not any(a['status']=='timeout' for a in pair):
            break
    return attempts


def batch(folder, jobs, workers, parent=None):
    folder.mkdir()
    runs, checks, selection = {}, [], []
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        src = Path(tmp)/'vertical.cpp'
        src.write_bytes(source('simulation/heave_speed/vertical.cpp',parent))
        exe = Path(tmp)/'vertical'
        subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-Wall','-Wextra',
                        str(src),'-o',str(exe)],check=True)
        for i,attempts in enumerate(pool.map(solve,((exe,j) for j in jobs))):
            stage,r,z,u,d = jobs[i]
            label = f'{stage}_{i:04d}'
            refs = []
            for pair in attempts:
                ids = []
                for row in pair:
                    key = tuple(row[k] for k in ('kind','r','zeta','speed_m_s','phase_deg','level','horizon'))
                    if key not in runs:
                        runs[key] = dict(run=f'{row["kind"]}{len(runs):05d}',**row)
                    ids.append(runs[key]['run'])
                refs.append(ids)
            for j,(a,b) in enumerate(zip(attempts,attempts[1:])):
                if a[0]['horizon']==b[0]['horizon']:
                    for k in range(2):
                        checks.append(dict(pair=label,low=refs[j][k],high=refs[j+1][k],
                                           final=j==len(attempts)-2,**gate(a[k],b[k])))
            selection.append(dict(pair=label,stage=stage,r=r,zeta=z,speed_m_s=u,phase_deg=d,
                                  low_B=refs[-2][0],low_C=refs[-2][1],B=refs[-1][0],C=refs[-1][1]))
    write(folder/'runs.csv',list(runs.values()))
    write(folder/'refinement.csv',checks)
    write(folder/'selection.csv',selection)
    print(len(jobs),'pairs,',len(runs),'distinct runs,',
          sum(not g['passed'] for g in checks),'failed checks,',
          sum(g['final'] and not g['passed'] for g in checks),'failed final checks')


def options():
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--parent',type=Path,help='Pinned H038 checkout or extracted source tree')
    return parser.parse_args()


if __name__=='__main__':
    args = options()
    assert ROOT/cfg['pilot']==m.CONFIG and w==m.w
    settings,jobs = design()
    batch(args.out,jobs,args.workers,args.parent)
    write(args.out/'screen.csv',settings)
    sources = [CONFIG,m.CONFIG,Path(__file__),Path(m.__file__),Path(m.carrier.__file__)]
    meta = dict(python=platform.python_version(),
                compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
                sha256={str(p.relative_to(ROOT)):digest(p) for p in sources})
    (args.out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
