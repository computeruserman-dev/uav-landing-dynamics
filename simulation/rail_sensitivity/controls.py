"""Check ramp timing against H033 and monitor unilateral force clipping at output nodes."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import sample

source,out=map(Path,sys.argv[1:])
sys.path.insert(0,str(source/'simulation/rail_random'))
import random_rail as rr

if not __debug__:
    raise SystemExit('Enable assertions')
rows=[]
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'solver'
    rr.build(exe)
    for filename in ['runs.csv','crossover/runs.csv']:
        with (sample.ROOT/'data/rail_thrust'/filename).open() as f:
            archive=list(csv.DictReader(f))
        for r in archive:
            if r['program']!='touch' or float(r['step_s'])!=.00025 or float(r['scale_ms']) not in (0,15.6,80):
                continue
            case=rr.solve(exe,rr.harmonic(float(r['base_deg'])),
                          'B' if r['kind']=='B' else 'C25D25',1.,.00025,ramp=float(r['scale_ms'])/1000)[0]
            assert case['status']=='complete' and case['returns']==int(r['recontacts'])
            df=case['peak_N']-float(r['peak_N'])
            da=case['az_m_s2']-float(r['az_max_m_s2'])
            assert abs(df)<1e-4 and abs(da)<1e-4,(r['run'],df,da)
            rows.append(dict(run=r['run'],peak_error_N=df,az_error_m_s2=da,returns=case['returns']))
    assert len(rows)==48
    print('H033',len(rows),'maximum errors',max(abs(r['peak_error_N']) for r in rows),
          max(abs(r['az_error_m_s2']) for r in rows))
    # Observe compressed, unloaded feet separately from positive clearance.
    cpp=rr.HERE/'landing.cpp'
    assert sample.digest(cpp)==json.loads((sample.ROOT/'data/rail_sensitivity/inputs.json').read_text())['source']['simulation/rail_random/landing.cpp']
    text=cpp.read_text()
    marker='if(L.trace &&'
    assert text.count(marker)==1
    text=text.replace(marker,'''for(int i=0;i<4;++i)
            if(p.gap[i]<0 && p.load[i]==0) printf("T %.12g %d %.12g %.12g\\n",t,i+1,p.gap[i],p.rate[i]);
        if(L.trace &&''')
    path=Path(tmp)/'watch.cpp'
    path.write_text(text)
    subprocess.run(['clang++','-O3','-std=c++17','-ffp-contract=off',str(path),'-o',str(exe)],check=True)
    checks=[]
    for x in sample.anchors():
        if x['factor']!='alpha':
            continue
        modes=rr.harmonic(x['phase']) if x['phase'] is not None else rr.track(x['seed'],10,x['position'])
        for k in sample.mounts:
            row,events,clips=rr.solve(exe,modes,k,1.5,.00025,alpha=x['alpha'])
            checks.append(dict(task=x['task'],mount=k,step_s=.00025,status=row['status'],
                               clipped_foot_nodes=len(clips),returns=row['returns']))
    print('Clipping',len(checks),sum(r['clipped_foot_nodes'] for r in checks))
for name,table in [('thrust',rows),('clipping',checks)]:
    with (out/(name+'.csv')).open('x',newline='') as f:
        w=csv.DictWriter(f,table[0],lineterminator='\n')
        w.writeheader()
        w.writerows(table)
