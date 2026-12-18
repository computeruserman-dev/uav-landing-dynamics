"""H030. Compare three moving masses using the unchanged H027 and H028 drivers."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import io
import json
from math import isclose, sqrt
from pathlib import Path
import platform
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'simulation/rail_travel'))
import extend
from extend import batch, cfg, read, model, metrics, num, write_table, digest
CONFIG=ROOT/'config/rail_mass/mass.json'
plan=json.loads(CONFIG.read_text())
ref=plan['reference_mu']
masses=sorted(plan['new_mu']+[ref])
base=ROOT/'data/rail_grid'
parent=ROOT/'data/rail_speed/inputs.json'


def near(a,b):
    assert isclose(float(a),float(b),abs_tol=1e-10,rel_tol=1e-9),(a,b)


def name(mu,key):
    return f'M{round(mu*100):03d}_{key}'


def hardware(mu,r,zeta):
    mass=model.m/mu
    wp=model.w/r
    k=mass*wp**2
    c=2*zeta*mass*wp
    amp=abs(model.Z)*model.rail['track_peak_m']
    return dict(mu=mu,r=r,zeta=zeta,pad_kg=mass,K_N_m=k,C_N_s_m=c,
                empty_peak_mm=1000*amp*r*r/abs(complex(1-r*r,2*zeta*r)),
                preload_mm=1000*mass*model.g/k,added_static_mm=1000*model.m*model.g/k)


def check_binding(p):
    initial=model.mp,model.kp,model.wp,metrics.mp,metrics.kp
    with batch.bound_mount(p,45) as case:
        m,k,c=p['pad_kg'],p['K_N_m'],p['C_N_s_m']
        for module in (model,metrics):
            near(module.mp,m)
            near(module.kp,k)
        near(case.cp,c)
        near(sqrt(k/m),model.wp)
        s,sd=.002,.17
        x=case.evaluate(.027,(model.h-.007,0,0,s,-1.,0,0,sd),True)
        assert x.force>0
        near(m*(x.rhs[7]+model.w**2*x.b),x.force-k*s-c*sd)
        near(x.rhs[4],x.force/model.m-model.g)
        surface=max(abs(case.base-case.stroke+a*case.pitch-b*case.roll) for a,b in model.feet)
        assert model.w*surface<cfg['speed_m_s']
    assert initial==(model.mp,model.kp,model.wp,metrics.mp,metrics.kp)


def settings():
    assert ROOT/plan['grid']==batch.CONFIG and ref==cfg['mu'] and cfg['speed_m_s']==1
    for path,sha in json.loads(parent.read_text())['sha256'].items():
        assert digest(ROOT/path)==sha,path
    assert len(extend.controls())==16
    mounts={}
    for row in read(batch.screen):
        mu,r,zeta=(float(row[k]) for k in ('mu','r','zeta'))
        if mu not in masses or r not in cfg['r'] or zeta not in cfg['zeta']:
            continue
        assert row['optional_preload_cap_ok']=='True' and row['screen']=='candidate'
        p=hardware(mu,r,zeta)
        for key,val in p.items():
            near(val,row[key])
        assert p['preload_mm']<=plan['preload_target_mm']
        key=f'C{round(100*r):02d}D{round(100*zeta):02d}'
        check_binding(p)
        mounts[name(mu,key)]=p
    assert len(mounts)==36
    return mounts


def run(folder,workers):
    mounts=settings()
    original={(r['run'],float(r['step_s'])):r for r in read(base/'runs.csv')}
    jobs=[(k,p,d) for k,p in mounts.items() if p['mu']!=ref for d in cfg['phase_deg']]
    assert len(jobs)==192
    folder.mkdir(parents=True,exist_ok=False)
    tests=[(k,None if k=='B' else mounts[name(ref,k)],plan['regression_phase_deg']) for k in plan['regression']]
    regression,runs,events,checks=[],[],[],[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for z in pool.map(extend.solve,tests):
            key=z['fields']['run']
            assert z['checks'][-1]['outcome']=='complete'
            for r in z['rows']:
                old=original[key,r['step_s']]
                for field in ('speed_m_s','contact_s','closing_m_s','first_N','peak_N','peak_s',
                              'gear_max_m','stroke_max_m','stroke_min_m','recontacts'):
                    near(old[field],r[field])
                regression.append(dict(run=key,step_s=r['step_s'],
                                       peak_difference_N=abs(float(old['peak_N'])-r['peak_N'])))
        write_table(folder/'regression.csv',regression)
        print('All parameter bindings and both H027 references passed.',flush=True)
        with gzip.GzipFile(filename=str(folder/'traces.csv.gz'),mode='xb',mtime=0) as gz:
            with io.TextIOWrapper(gz,newline='') as f:
                writer=csv.writer(f)
                writer.writerow(['run','elapsed_s','F1_N','s_m','sd_m_s','az_m_s2','gap_min_m'])
                for i,res in enumerate(pool.map(extend.solve,jobs),1):
                    fields=res['fields']
                    for r in res['rows']:
                        runs.append(dict(**fields,retained=r is res['rows'][-1],**r))
                    for ch in res['checks']:
                        checks.append(dict(**fields,final=ch is res['checks'][-1],**ch))
                    events.extend(dict(**fields,**e) for e in res['events'])
                    for pt in res['trace']:
                        writer.writerow([fields['run'],*(format(x,'.12g') for x in pt)])
                    if i%8==0:
                        print(fields['mount'],Counter(ch['outcome'] for ch in checks
                                  if ch['final'] and ch['mount']==fields['mount']),flush=True)
    for stem,rows in [('runs',runs),('refinement',checks),('events',events)]:
        write_table(folder/(stem+'.csv'),rows)
    paths=[CONFIG,Path(__file__),parent,*(ROOT/p for p in json.loads(parent.read_text())['sha256'])]
    meta=dict(python=platform.python_version(),sha256={str(p.resolve().relative_to(ROOT)):digest(p) for p in paths})
    (folder/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(Counter(ch['outcome'] for ch in checks if ch['final']))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
