"""Independent joins and intentional in-memory corruptions. Never edit archives."""
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import sys

root=Path(__file__).resolve().parents[3]
out=Path(sys.argv[1])


def read(p):
    with p.open() as source:
        return list(csv.DictReader(source))


def near(x,y):
    assert math.isclose(float(x),float(y),rel_tol=2e-10,abs_tol=1e-9),(x,y)


def check_independent(table,rows):
    assert len(table)==2 and {r['kind'] for r in table}=={'A','D'}
    for r in table:
        keys={'kind','continuous_N','continuous_s','node_N','node_s','delta_N'}
        assert set(r)==keys and all(math.isfinite(float(r[k])) for k in keys-{'kind'})
        name={'A':'V100_A','D':'V100_D_C25D25'}[r['kind']]
        case,=[v for v in rows if v['run']==name and float(v['step_s'])==.00025]
        near(r['node_N'],case['peak_N'])
        near(r['node_s'],case['peak_s'])
        near(r['delta_N'],float(r['continuous_N'])-float(r['node_N']))
        assert abs(float(r['delta_N']))<.01
        assert 0<float(r['continuous_s'])<.1
        assert abs(float(r['continuous_s'])-float(r['node_s']))<.00025


def check(rows,pairs):
    assert len(rows)==394 and len(pairs)==288
    idx={}
    for r in rows:
        key=r['run'],float(r['step_s'])
        assert key not in idx
        idx[key]=r
        assert r['status']=='resolved' and not r['stop']
        near(r['duration_s'],16)
        for k,v in r.items():
            if v and k not in ('run','mount','kind','status','tension','early_repeat'):
                assert math.isfinite(float(v))
            if v and (k.endswith('_peak_s') or k.endswith('_time_s') or k=='peak_s'):
                assert 0<=float(v)<=float(r['duration_s'])
        assert float(r['energy_error'])<=.001 and float(r['repeat_m'])<=1e-5
        assert float(r['repeat_m_s'])<=1e-4 and 0<float(r['gear_max_m'])<.03
        near(r['max_foot_N'],max(float(r[f'N{i}_max_N']) for i in range(1,5)))
        near(r['az_max_m_s2'],float(r['peak_N'])/2.35-9.81)
        if r['kind'] in 'CD':
            assert -.02<float(r['stroke_min_m'])<=float(r['stroke_max_m'])<.03
            assert str(float(r['min_mount_N'])<0)==r['tension']
            assert float(r['min_mount_N'])<=float(r['max_mount_N'])
        else:
            assert not any(r[k] for k in ('min_mount_N','max_mount_N','stroke_max_m'))
        if r['kind'] in 'AD':
            assert not r['contact_phase_deg'] and abs(float(r['contact_s']))<1e-15
        if key in old:
            for k in ['peak_N','first_N','gear_max_m','contact_s','recontacts','min_mount_N','stroke_max_m']:
                if r[k]:
                    near(r[k],old[key][k])
    assert {p['run'] for p in pairs}==set(source)
    groups=defaultdict(list)
    for p in pairs:
        h=source[p['run']]
        step=float(p['step_s'])
        assert p['mount']==h['mount'] and p['phase_deg']==h['phase_deg']
        assert step==min(float(h['B_step_s']),float(h['C_step_s']))
        high,low=[],[]
        for k in 'ABCD':
            name=p[k+'_run']
            r=idx[name,step]
            assert r['kind']==k and float(r['speed_m_s'])==float(h['speed_m_s'])
            if k in 'BC':
                assert name==h['run' if k=='C' else 'B_run'] and r['base_phase_deg']==p['phase_deg']
            if k in 'CD':
                assert r['mount']==p['mount']
            near(p[k+'_N'],r['peak_N'])
            high.append(float(r['peak_N']))
            low.append(float((idx if (name,step*2) in idx else old)[name,step*2]['peak_N']))
        a,b,c,d=high
        near(p['G0_N'],a-d)
        near(p['Gv_N'],b-c)
        near(p['I_N'],(b-a)-(c-d))
        ar,br,cr,dr=[idx[p[k+'_run'],step] for k in 'ABCD']
        near(p['B_minus_A_returns'],int(br['recontacts'])-int(ar['recontacts']))
        near(p['C_minus_D_returns'],int(cr['recontacts'])-int(dr['recontacts']))
        near(p['C_minus_D_leg_N'],float(cr['max_foot_N'])-float(dr['max_foot_N']))
        near(p['C_minus_D_down_mm'],1000*(float(cr['stroke_max_m'])-float(dr['stroke_max_m'])))
        near(p['contact_C_minus_B_s'],float(cr['contact_s'])-float(br['contact_s']))
        near(p['reduction_pct'],100*(1-c/b))
        near(p['previous_I_N'],low[1]-low[2]-low[0]+low[3])
        near(p['previous_pct'],100*(1-low[2]/low[1]))
        near(p['peak_change_sum_N'],sum(abs(t-u) for t,u in zip(high,low)))
        assert p['direction']=='lower' and min(float(p[k]) for k in ('reduction_pct','previous_pct'))>.5
        groups[p['speed_m_s'],p['mount']].append(p)
    assert len(groups)==36 and len(summary)==36
    for s in summary:
        g=groups.pop((s['speed_m_s'],s['mount']))
        assert sorted(int(p['phase_deg']) for p in g)==list(range(0,360,45))
        for k,v in s.items():
            if k=='within_step_scale':
                assert int(v)==sum(abs(float(p['I_N']))<=float(p['peak_change_sum_N']) for p in g)
            elif k.startswith(('min_','max_','median_')):
                f,col=k.split('_',1)
                near(v,{'min':min,'max':max,'median':median}[f](float(p[col]) for p in g))


if not __debug__:
    raise SystemExit('Enable assertions')
old={}
for folder,prefix in [('rail_grid','V100_'),('rail_speed','')]:
    for r in read(root/f'data/{folder}/runs.csv'):
        old[prefix+r['run'],float(r['step_s'])]=r
    checks=read(root/f'data/{folder}/refinement.csv')
    assert all(x['passed']=='True' for x in checks if x['final']=='True')
source={r['run']:r for r in read(root/'data/rail_speed/pairs.csv')}
rows=read(out/'stationary_runs.csv')+read(out/'moving_runs.csv')
pairs=read(out/'factorial_pairs.csv')
summary=read(out/'summary.csv')
check(rows,pairs)
hashes=json.loads((out/'inputs.json').read_text())['sha256']
assert {'simulation/rail_controls/verify.py','data/rail_controls/independent.csv'}<=hashes.keys()
assert {Path(k).name for k in hashes if k.startswith('data/rail_controls/')}=={p.name for p in out.glob('*.csv')}
for path,sha in hashes.items():
    p=out/Path(path).name if path.startswith('data/rail_controls/') else root/path
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha,path
independent=read(out/'independent.csv')
check_independent(independent,rows)
invalid=[independent[:1],[independent[0]]*2]
for key,value in [('node_N','0'),('continuous_s','0.2'),('delta_N','nan'),('continuous_N','135')]:
    invalid.append([independent[0],dict(independent[1],**{key:value})])
for altered in invalid:
    try:
        check_independent(altered,rows)
    except AssertionError:
        continue
    raise AssertionError('Accepted altered independent solution')
negative=next(r for r in rows if r['kind']=='C' and r['tension']=='True')
tests=[(rows[0],k,v) for k,v in [('peak_N','nan'),('peak_s','inf'),('gear_max_m','15'),
       ('run',rows[2]['run']),('cycle_peak_s','17'),('stop','gear')]]
tests.extend([(negative,'min_mount_N',str(abs(float(negative['min_mount_N'])))),
              (pairs[0],'B_minus_A_returns','99'),
              (pairs[0],'B_run',pairs[1]['B_run']),(pairs[0],'I_N','0')])
for row,key,value in tests:
    saved=row[key]
    row[key]=value
    try:
        check(rows,pairs)
    except AssertionError:
        pass
    else:
        raise AssertionError(key)
    finally:
        row[key]=saved
print('394 integrations, 288 contrasts, 36 summaries, 2 independent peaks,',
      len(tests)+len(invalid),'corruptions rejected')
print(Counter((r['kind'],r['early_repeat']) for r in rows))
events=defaultdict(list)
for e in read(out/'events.csv'):
    events[e['run'],float(e['step_s'])].append(e)
for r in rows:
    seq=events[r['run'],float(r['step_s'])]
    engaged=set()
    open_at=[]
    last=-1
    for e in seq:
        t=float(e['elapsed_s'])
        assert last<=t<=16 and e['foot'] in '1234'
        if e['event']=='strike':
            assert e['foot'] not in engaged
            engaged.add(e['foot'])
        else:
            assert e['event']=='release'
            engaged.remove(e['foot'])
            if not engaged:
                open_at.append(t)
        last=t
    assert len(engaged)==4 and len(open_at)==int(r['recontacts'])
    if open_at:
        near(open_at[0],r['release_s'])
print('Ordered events and complete returns passed')
