"""Numerical reference tests for H025, then audit a saved run if a directory is supplied."""
import csv
import gzip
import hashlib
import json
from math import sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_pilot'))
from model import (Landing, simulate, g, h, kg, kp, limit, m, mp, num, w)
from metrics import crossings


def reference_tests():
    c = Landing('C')
    assert abs(abs(c.base)-0.000951)<5e-7
    gain = abs(1-c.stroke/c.base)
    assert abs(gain-abs(complex(kp,w*c.cp)/complex(kp-mp*w*w,w*c.cp))) < 1e-12
    # Stationary C: gravity, guide preload and four elastic reactions.
    c.base = c.pitch = c.stroke = 0j
    s = m*g/kp
    u = (h-s-m*g/(4*kg),0.,0.,s,0.,0.,0.,0.)
    assert max(map(abs,c.evaluate(0.,u))) < 1e-11
    # An unloading clamp still has negative geometric gaps.
    z = h-0.001
    p = c.evaluate(0.,(z,0,0,0,4,0,0,0),True)
    assert p.clamped and max(p.gaps)<0 and p.force==0 and p.power<0
    try:
        Landing('C',speed=0.001).approach()
    except ValueError:
        pass
    else:
        raise AssertionError('Nonmonotone approach accepted')
    # Symmetric elastic A. Compare with Eq. (27) and one free-flight arc.
    v = 1.5
    model = Landing('A',speed=v,alpha=0)
    hist,initial,stop = simulate(model,num['fine_s'],1)
    assert initial==[0,1,2,3] and not stop
    d = (m*g+sqrt((m*g)**2+4*kg*m*v**2))/(4*kg)
    error = abs(max(-p.gaps[0] for p in hist)-d)
    assert error<1e-6
    assert max(abs(p.energy-hist[0].energy) for p in hist) < 1e-6
    _,flights,warnings = crossings(model,hist,initial)
    t1,t2 = flights[0]
    assert not warnings and abs(t2-t1-2*v/g)<1e-7
    # Trip the gear and each pad boundary separately, retaining the limiting state.
    for model,reason in [(Landing('A',speed=2.,alpha=0),'gear'),
                         (Landing('C',compression=.010),'compression'),
                         (Landing('C',extension=.001),'extension')]:
        hist,_,stop = simulate(model,num['fine_s'],1)
        assert stop==reason
        last = hist[-1]
        assert min(abs(min(last.gaps)+limit),abs(last.u[3]-model.compression),
                   abs(last.u[3]+model.extension)) < 1e-10
    # At very low impact speed use the uninterrupted support rule.
    from metrics import summary
    model = Landing('A',speed=.02)
    hist,initial,stop = simulate(model,num['medium_s'],3)
    row,events = summary(model,num['medium_s'],hist,initial,stop)
    assert row['recontacts']==0 and 0.07 < row['first_end_s'] < .11 and row['cycle_N']==row['first_N']
    print(f'Equilibrium, clamp, approach guard, stop and sustained-contact checks passed. '
          f'Elastic turning error {1e6*error:.4g} um, flight time error {abs(t2-t1-2*v/g):.3g} s. '
          f'Unloaded H = {gain:.7f}.')


def audit(path):
    meta = json.loads((path/'inputs.json').read_text())
    for name,expected in meta['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected, name

    def rows(name):
        with (path/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))

    final = {r['run']:r['grid_to'] for r in rows('refinement') if r['classification_grid']=='True'}
    runs = {r['run']:r for r in rows('runs') if r['planned_cycles']=='20' and r['grid']==final[r['run']]}
    checks = {r['run']:r['passed']=='True' for r in rows('refinement') if r['classification_grid']=='True'}
    assert len(runs)==len(checks)==31
    if meta['switch_bisections']:
        assert all(checks.values())
        assert all(r['status']=='resolved' and r['cycle_N']==r['first_N']==r['peak_N']
                   for r in runs.values())
        assert sum(r['status']=='timeout' for r in rows('runs')
                   if r['planned_cycles']=='10' and r['grid']==final[r['run']])==12
    active = {name:set() for name in runs}
    flights = {name:0 for name in runs}
    for event in rows('events'):
        name = event['run']
        foot = event['foot']
        rate = float(event['gap_rate_m_s'])
        if event['event']=='strike':
            assert rate < 0 and foot not in active[name]
            if not active[name] and float(event['elapsed_s'])>0:
                flights[name] += 1
            active[name].add(foot)
        else:
            assert rate > 0 and event['event']=='release'
            active[name].remove(foot)
    for name,r in runs.items():
        assert len(active[name])==4 and flights[name]==int(r['recontacts'])
    pairs = rows('pairs')
    assert len(pairs)==16
    for pair in pairs:
        b,c = pair['B'],pair['C']
        for metric,field in [('whole','peak_N'),('first','first_N')]:
            eta = pair['eta_'+metric]
            if checks[b] and checks[c]:
                assert abs(float(eta)-float(runs[c][field])/float(runs[b][field]))<1e-10
            else:
                assert not eta
    for k in 'BC':
        for phase in (0,90):
            x,y = (runs[k+'R'+str(t)] for t in (phase,phase+180))
            assert abs(float(x['peak_N'])-float(y['peak_N']))<1e-7
            assert x['recontacts']==y['recontacts']
            for i in range(1,5):
                assert abs(float(x[f'N{i}_max_N'])-float(y[f'N{5-i}_max_N']))<1e-7
        # Reconstruct simultaneous sum, acceleration and peak directly from every trace row.
        peak = 0.
        with gzip.open(path/(k+'0.csv.gz'),'rt') as f:
            for j,r in enumerate(csv.DictReader(f)):
                n = sum(float(r[f'N{i}_N']) for i in range(1,5))
                assert abs(n-float(r['F1_N']))<1e-9
                assert abs(n/m-g-float(r['az_m_s2']))<1e-9
                peak = max(peak,n)
        assert j==64000 and abs(peak-float(runs[k+'0']['peak_N']))<1e-8
    print('Input hashes, 31 histories, foot events, 16 pairs, mirrored peaks and reference traces passed.')
    if (path/'replay.csv').exists():
        replay = rows('replay')
        assert len(replay)==6
        for r in replay:
            phase = r['nominal_base_deg']
            assert r['passed']=='True'
            if float(r['step_s'])==num['fine_s']:
                coupled = runs['C'+phase]
                assert r['contact_s']==coupled['contact_s']
                assert r['closing_m_s']==coupled['closing_m_s']
                assert abs(float(r['peak_N'])-float(runs['B'+phase]['peak_N']))<0.07
                assert float(r['peak_N'])-float(coupled['peak_N'])>31
        print('Three replay contrasts passed.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    reference_tests()
    if len(sys.argv)>1:
        audit(Path(sys.argv[1]))
