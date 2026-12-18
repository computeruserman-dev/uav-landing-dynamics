"""Compare selected reductions with the four-support H025 solver on a finer grid."""
from math import pi
from pathlib import Path
import sys

from sweep import cfg, m, num, read, write
import metrics


def replay_cycles(row):
    # Include the short late flight beyond 2.55 s in the V check.
    return 4 if row['family']=='V' and float(row['speed_m_s'])==.7 else 1


def check(r):
    f = r['family']
    speed, phase = float(r['speed_m_s']), float(r['phase_deg'])
    kind = r['kind']
    # Reuse the pilot input convention with a real gain and zero pitch.
    m.w = metrics.w = cfg['omega_rad_s'][f]
    m.freq = metrics.freq = m.w/(2*pi)
    m.Z = complex(speed/m.w/m.rail['track_peak_m'])
    m.LT = 0j
    case = m.Landing(kind, phase)
    dt = 1/(m.freq*cfg['steps_per_cycle'][f]*2**int(r['level']))
    hist, ids, stop = m.simulate(case,dt,replay_cycles(r))
    assert stop == r['stop'] and ids == [0,1,2,3]
    events, flights, issues = metrics.crossings(case,hist,ids)
    assert not issues, issues
    assert all(p.u[1]==p.u[2]==0 and not p.clamped for p in hist)
    start = hist[0].t
    end = hist[-1].t-start
    assert abs(start-float(r['contact_s'])) < 1e-11
    assert abs(hist[0].rates[0]+float(r['closing_m_s'])) < 1e-10
    switches = [float(v) for v in r['switches_s'].split('|') if v and float(v)<=end+1e-9]
    groups = metrics.sequence(events)[1:]
    assert len(groups)==len(switches)
    errors = [abs(end-float(r['elapsed_s'])) if stop else 0.]
    for i, ((t, ids), ref) in enumerate(zip(groups,switches)):
        assert ids=={(j,'strike' if i%2 else 'release') for j in range(1,5)}
        errors.append(abs(t-ref))
    assert max(errors)<num['event_s']
    peak = max(p.force for p in hist)
    assert float(r['peak_s']) <= end+1e-9
    change = abs(peak/float(r['peak_N'])-1)
    gear = -min(p.gaps[0] for p in hist)
    stroke = max(p.u[3] for p in hist)
    assert change < num['peak_relative']
    assert abs(gear-float(r['gear_m'])) < num['travel_m']
    if kind=='C':
        assert float(r['stroke_peak_s']) <= end+1e-9
        assert abs(stroke-float(r['max_m'])) < num['travel_m']
    clearance = min(m.limit-gear,case.compression-stroke,
                    case.extension+min(p.u[3] for p in hist))
    if not stop:
        assert clearance>max(abs(gear-float(r['gear_m'])),abs(stroke-float(r['max_m'])))
    return dict(stage=r['stage'],family=f,speed_m_s=speed,phase_deg=phase,kind=kind,
                step_s=dt,end_s=end,stop=stop,peak_N=peak,peak_change=change,
                gear_m=gear,max_m=stroke,margin_m=clearance,returns=len(flights),
                max_event_change_s=max(errors),energy_error=metrics.energy_error(hist,case.speed))


def selected(folder):
    """Select each retained B and C row once, in replay order."""
    rows = read(folder/'runs.csv')+read(folder/'extra/runs.csv')
    index = {(r['stage'],r['family'],float(r['speed_m_s']),float(r['phase_deg']),r['kind']):r
             for r in rows}
    chosen = [('reference',f,cfg['reference_m_s'],0) for f in 'MV']
    chosen.extend([('main','V',.8,0),('main','V',.9,180),('main','V',.9,270),
                   ('main','V',.93,270),('late','V',.7,300),('phase','M',.95,255),
                   ('episode','V',.43,30),('episode','V',.44,30)])
    for speed in (.93,.938):
        candidates = [k[:-1] for k in index if k[0]=='local' and k[2]==speed and k[-1]=='B']
        chosen.append(max(candidates,key=lambda k:float(index[k+('C',)]['peak_N'])/
                                                  float(index[k+('B',)]['peak_N'])))
    for k,r in index.items():
        if not r['stop'] and min(m.limit-float(r['gear_m']),m.pad['compression_m']-float(r['max_m']),
                                 m.pad['extension_m']+float(r['min_m']))<num['travel_m']:
            chosen.append(k[:-1])
    return [index[job+(kind,)] for job in dict.fromkeys(chosen) for kind in 'BC']


def main(folder):
    checks = []
    for row in selected(folder):
        result = check(row)
        assert result['energy_error']<num['balance_relative']
        checks.append(result)
    write(folder/'replay.csv', checks)
    print(len(checks),'four-foot histories checked')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    main(Path(sys.argv[1]))
