"""H039. Reconstruct approach and verify archived runs and numerical gates."""
from collections import Counter
from cmath import phase, rect
import csv
import json
from math import cos, degrees, isclose, isfinite, pi, radians
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
cfg = json.loads((ROOT/'config/mount_heave/grid.json').read_text())
pilot = json.loads((ROOT/cfg['pilot']).read_text())
ac, pad, n = (pilot[k] for k in ('aircraft', 'trial_mount', 'numerics'))
m, g, v = ac['mass_kg'], ac['gravity_m_s2'], pilot['cases']['descent_m_s']
mp, w = m/pad['aircraft_to_pad_mass'], 2*pi*cfg['frequency_Hz']
leg, up, down = ac['gear_limit_m'], pad['extension_m'], pad['compression_m']


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def near(x, y):
    assert isclose(float(x), y, abs_tol=1e-10, rel_tol=1e-10), (x, y)


def hardware(row):
    k = mp*(w/float(row['r']))**2
    c = 2*float(row['zeta'])*(mp*k)**.5
    transfer = 1+mp*w*w/(k-mp*w*w+1j*w*c)
    u = float(row['speed_m_s'])
    free, q = u*abs(1-transfer)/w, u*abs(transfer)/v
    failures = []
    if m*g/k >= down or m*g/(4*ac['k_per_foot_N_m']) >= leg:
        failures.append('static')
    if free >= min(up, down):
        failures.append('stroke')
    if max(q,u/v) >= 1:
        failures.append('approach')
    if 'group' in row:
        for key, value in zip(('K_N_m','c_N_s_m','static_m','preload_m','free_m','q','lag_deg'),
                              (k,c,m*g/k,mp*g/k,free,q,-degrees(phase(transfer)))):
            near(row[key],value)
        assert row['status'] == ('+'.join(failures) or 'admit')
    else:
        assert not failures
    return transfer


def events(row):
    return [float(t) for t in row['switches_s'].split('|') if t]


def check_reaction(a,b,label):
    """Withhold the support interpretation on zero or inconsistent minima."""
    x,y = float(a),float(b)
    assert isfinite(x) and isfinite(y) and x*y>0, (label,'reaction_N',x,y)


def history(row):
    def f(k):
        return float(row[k])
    passive = row['kind']=='C'
    assert passive or (row['kind']=='B' and not row['r'] and not row['zeta'])
    h = hardware(row) if passive else 1
    u, tc = f('speed_m_s'), f('contact_s')
    surface = h*rect(u/w,radians(f('phase_deg'))+w*tc)
    near(-v*tc,surface.real)
    near(f('closing_m_s'),v-w*surface.imag)
    near(cos(radians(f('surface_deg'))-phase(surface)),1.)
    assert 0<u<v and f('closing_m_s')>0
    level = int(row['level'])
    assert 1<=level<=len(cfg['steps_per_cycle']) and row['horizon'] in ('1','2')
    near(f('step_s')*cfg['steps_per_cycle'][level-1],2*pi/w)
    end = f('elapsed_s')
    total = f('horizon')*cfg['cycles']*2*pi/w
    times = events(row)
    assert all(0<=a<b for a,b in zip([0]+times,times+[end]))
    assert len(times)//2 == f('returns')
    assert 0<f('first_s')<=(times[0] if times else end)
    assert 0<f('peak_s')<=end and sum(t<=f('peak_s') for t in times)%2==0
    assert f('episode')==1+sum(t<=f('peak_s') for t in times[1::2])
    assert 0<f('cycle_N')<=f('first_N')<=f('peak_N')
    assert 0<=f('end_load_N')<=f('peak_N')
    near(f('peak_N'),4*f('foot_N'))
    near(f('az_m_s2'),f('peak_N')/m-g)
    if times:
        near(f('peak_N'),max(f('first_N'),f('later_N')))
    else:
        near(f('first_N'),f('cycle_N'))
    if passive:
        assert isfinite(f('reaction_N')) and 0<=f('stroke_peak_s')<=end
    else:
        assert not row['reaction_N'] and f('min_m')==f('max_m')==f('end_rate_m_s')==0
    assert -up-1e-10<=f('min_m')<=f('end_stroke_m')<=f('max_m')<=down+1e-10
    assert 0<f('gear_m')<=leg+1e-10
    if row['stop']:
        assert end<=total and not any(row[k] for k in ('dq_m','dv_m_s','tail_gap_m'))
        if row['stop']=='gear':
            near(f('gear_m'),leg)
        else:
            assert passive and row['stop'] in ('compression','extension')
            bound = down if row['stop']=='compression' else -up
            near(f('end_stroke_m'),bound)
            assert f('end_rate_m_s')*bound>=0
        status = 'stop'
    else:
        near(end,total)
        assert f('gear_m')<leg and -up<f('min_m')<=f('max_m')<down
        periodic = (0<=f('dq_m')<=n['repeat_m'] and 0<=f('dv_m_s')<=n['repeat_m_s']
                    and f('tail_gap_m')<0)
        status = 'complete' if periodic else 'timeout'
    assert 0<=f('error_J')<float('inf')
    if f('uncertain') or f('error_J')>n['balance_relative']*m*v*v/2:
        status = 'unresolved'
    assert row['status']==status


def verify(folder):
    folder = Path(folder)
    rows, pairs, checks = [read(folder/(k+'.csv')) for k in ('runs','selection','refinement')]
    by_id = {r['run']:r for r in rows}
    selected = {p['pair']:p for p in pairs}
    assert len(rows)==len(by_id)>0 and len(pairs)==len(selected)>0
    if (folder/'screen.csv').exists():
        expected = Counter()
        for s in read(folder/'screen.csv'):
            hardware(s)
            if s['status']!='admit':
                continue
            if s['group']=='fixed':
                phases = list(range(0,360,cfg['phase_step_deg']))+cfg['extra_common_deg']
            elif s['group']=='slow':
                near(s['q'],cfg['q'])
                phases = [x+degrees(cfg['q']*cos(radians(x)))+float(s['lag_deg'])
                          for x in cfg['surface_angles_deg']]
            else:
                phases = [float(s['phase_deg'])]
            for d in phases:
                expected[s['r'],s['zeta'],s['speed_m_s'],round(d,9)] += 1
        assert expected==Counter((p['r'],p['zeta'],p['speed_m_s'],round(float(p['phase_deg']),9))
                                 for p in pairs)
    for row in rows:
        history(row)
    retained, used = set(), set()
    for check in checks:
        p = selected[check['pair']]
        a,b = (by_id[check[k]] for k in ('low','high'))
        used.update((a['run'],b['run']))
        assert int(a['level'])+1==int(b['level']) and a['horizon']==b['horizon']
        assert a['kind']==b['kind']
        for k in ('speed_m_s','phase_deg')+(('r','zeta') if b['kind']=='C' else ()):
            assert a[k]==b[k]==p[k]
        x,y = events(a),events(b)
        same = len(x)==len(y) and (a['stop'],a['episode'])==(b['stop'],b['episode'])
        x.append(float(a['elapsed_s']))
        y.append(float(b['elapsed_s']))
        dt = max(abs(t-u) for t,u in zip(x,y))
        force = max(abs(float(a[k])/float(b[k])-1) for k in ('peak_N','cycle_N','first_N'))
        travel = max(abs(float(a[k])-float(b[k])) for k in ('gear_m','min_m','max_m'))
        near(check['time_s'],dt)
        near(check['load_relative'],force)
        near(check['travel_m'],travel)
        ok = (same and a['status']==b['status'] in ('complete','stop') and dt<=n['event_s']
              and force<=n['peak_relative'] and travel<=n['travel_m'])
        assert check['same']==str(same) and check['passed']==str(ok)
        if check['final']=='True':
            k = b['kind']
            assert ok and p[k]==b['run'] and p['low_'+k]==a['run'],p['pair']
            if k=='C':
                check_reaction(a['reaction_N'],b['reaction_N'],p['pair'])
            assert (p['pair'],k) not in retained
            retained.add((p['pair'],k))
            for field in ('level','horizon'):
                assert b[field]==by_id[p['B']][field]
    assert len(retained)==2*len(pairs) and used==set(by_id)
    print(f'Verified {len(rows)} runs, {len(checks)} grid comparisons and {len(pairs)} final pairs.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    verify(sys.argv[1])
