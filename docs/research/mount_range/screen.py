"""H026 analytical rail mount screen. No integration of landing trajectories."""
import argparse
import csv
import json
import sys
from itertools import product
from math import hypot, inf, isclose, pi, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'docs/dynamics'))
import check_carriers as carrier

grid = json.loads((ROOT / 'config/mount_range/grid.json').read_text())
pilot = json.loads((ROOT / grid['pilot']).read_text())
ac, pad, rail, cases = (pilot[k] for k in ('aircraft', 'trial_mount', 'rail', 'cases'))
m, g = ac['mass_kg'], ac['gravity_m_s2']
weight = m*g
kg4, leg = 4*ac['k_per_foot_N_m'], ac['gear_limit_m']
plus, minus = pad['compression_m'], pad['extension_m']
freq = rail['speed_m_s']/rail['wavelength_m']
omega = 2*pi*freq
z, lt = carrier.gains(rail['speed_m_s'], rail['wavelength_m'])
base = rail['track_peak_m']*z
pitch = rail['track_peak_m']*lt/carrier.L
speeds = sorted([cases['descent_m_s'], *cases['other_speeds_m_s']])
damping = sorted([pad['zeta'], *cases['other_zeta']])


def fixed_base_limits(v):
    """Sufficient stiffness thresholds from the symmetric stationary energy ellipse."""
    e = m*v*v + weight**2/kg4
    compression = (e + 2*weight*plus)/plus**2
    extension = (e - 2*weight*minus)/minus**2
    room = kg4*leg**2 - 2*weight*leg - m*v*v
    gear = weight**2/room if room > 0 else inf
    return compression, extension, gear


def margins(k, v):
    """Distance to each limit at the extrema of the energy ellipse."""
    e = m*v*v + weight**2*(1/k + 1/kg4)
    radius = sqrt(e/k)
    return (plus - weight/k - radius, minus + weight/k - radius,
            leg - weight/kg4 - sqrt(e/kg4))


def passes_static(k):
    return k > weight/plus and kg4 > weight/leg


def evaluate(mu, r, zeta):
    mass = m/mu
    wp = omega/r
    k = mass*wp**2
    c = 2*zeta*mass*wp
    preload = mass*g/k
    sag = weight/k
    stroke = -mass*omega**2*base / complex(k-mass*omega**2, c*omega)
    amp = abs(stroke)
    vmax = omega*max(abs(base-stroke+x*pitch) for x in (-ac['a_m'],ac['a_m']))
    # The static and empty-pad checks apply to different states.
    reasons = []
    if not passes_static(k):
        reasons.append('static_limit')
    if amp >= min(plus, minus):
        reasons.append('unloaded_limit')
    if vmax >= min(speeds):
        reasons.append('approach_guard')
    row = dict(mu=mu, r=r, zeta=zeta, pad_kg=mass, unloaded_Hz=wp/(2*pi),
               K_N_m=k, C_N_s_m=c, preload_N=mass*g, preload_mm=1000*preload,
               total_static_shortening_mm=1000*(preload+sag),
               added_static_mm=1000*sag, static_compression_left_mm=1000*(plus-sag),
               static_extension_left_mm=1000*(minus+sag), empty_peak_mm=1000*amp,
               empty_nearest_stop_mm=1000*(min(plus,minus)-amp),
               empty_max_tip_speed_m_s=vmax, screen='|'.join(reasons) or 'candidate',
               optional_preload_cap_ok=preload <= grid['optional_preload_cap_m'])
    for speed in speeds:
        key = 'fixed_' + str(speed).replace('.', 'p') + '_m_s'
        row[key] = 'bounded' if min(margins(k,speed)) > 0 else 'inconclusive'
    return row


def verify(rows):
    assert 0 < freq <= rail['max_Hz'] and min(damping) > 0
    assert passes_static((1+1e-8)*weight/plus)
    assert not passes_static(weight/plus)
    assert not passes_static((1-1e-8)*weight/plus)
    for row in rows:
        mu, r, zeta = row['mu'], row['r'], row['zeta']
        k = row['K_N_m']
        assert passes_static(k) == (r < omega*sqrt(plus/(mu*g)))
        assert isclose(row['preload_mm'], 1000*g*r*r/omega**2)
        assert isclose(row['added_static_mm'], mu*row['preload_mm'])
        amp = abs(base)*r*r/hypot(1-r*r, 2*zeta*r)
        assert isclose(1000*amp, row['empty_peak_mm'])
        assert isclose(row['C_N_s_m']/(2*sqrt(k*m/mu)), zeta)
        for v in speeds:
            assert (min(margins(k,v)) > 0) == (k > max(fixed_base_limits(v)))
    for v in speeds:
        threshold = max(fixed_base_limits(v))
        assert abs(min(margins(threshold,v))) < 1e-12
        assert min(margins(threshold*1.00001,v)) > 0
        assert min(margins(threshold*0.99999,v)) < 0
    # Check against the evaluated H025 mount, including its complex stroke.
    sys.path.insert(0, str(ROOT / 'simulation/rail_pilot'))
    import model
    reference = model.Landing('C')
    pilot_row = evaluate(pad['aircraft_to_pad_mass'], freq/pad['unloaded_Hz'], pad['zeta'])
    assert pilot_row in rows and pilot_row['screen']=='candidate'
    assert isclose(pilot_row['K_N_m'], model.kp)
    assert isclose(pilot_row['C_N_s_m'], reference.cp)
    assert isclose(pilot_row['empty_peak_mm'], 1000*abs(reference.stroke))
    assert isclose(pilot_row['added_static_mm'], 1000*model.m*model.g/model.kp)


def main(path):
    if not __debug__:
        raise SystemExit('Enable assertions')
    rows = [evaluate(*triple) for triple in product(grid['mass_ratios'],
                                                    grid['frequency_ratios'], damping)]
    verify(rows)
    for mu in grid['mass_ratios']:
        kept = [p for p in rows if p['mu']==mu and p['screen']=='candidate']
        print(f'mu={mu:.2f}  r_static < {omega*sqrt(plus/(mu*g)):.8f}  '
              f'candidates={len(kept)}  max empty stroke={max(p["empty_peak_mm"] for p in kept):.5f} mm')
    for v in speeds:
        ks = fixed_base_limits(v)
        print(f'Fixed base {v} m/s, K thresholds in N/m', *(round(x,4) for x in ks))
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open('x',newline='') as out:
        writer = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v,'.12g') if isinstance(v,float) else v
                             for k,v in row.items()})
    print('All algebra and H025 consistency checks passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path,help='A new CSV path')
    main(parser.parse_args().out)
