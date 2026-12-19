"""E03. Spatial synthesis, SI inputs, time integration and paired grid checks."""
import cmath
import functools
import json
import math
from pathlib import Path
import random
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'docs/dynamics'))
from check_carriers import gains, L

DESIGN = ROOT/'config/rail_random/design.json'
PILOT = ROOT/'config/rail_pilot/benchmark.json'
cfg = json.loads(DESIGN.read_text())
bench = json.loads(PILOT.read_text())
ac, pad, num = (bench[k] for k in ('aircraft', 'trial_mount', 'numerics'))
PI2 = math.tau


def variance(lo, hi, A, n):
    """One-sided spatial integral in m²."""
    return 1e-6 * A * (hi**(1-n) - lo**(1-n)) / (1-n)


def cells():
    """Split bins exactly at all spectral and bandwidth edges."""
    edges = cfg['spatial_breaks_cpm']
    for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
        cuts = [lo] + [x for x in (cfg['common_cap_cpm'], 0.3) if lo < x < hi] + [hi]
        for x, y in zip(cuts, cuts[1:]):
            count = math.ceil((y-x)/cfg['spacing_cpm'])
            for j in range(count):
                left, right = x+(y-x)*j/count, x+(y-x)*(j+1)/count
                area = variance(left, right, cfg['coefficient_mm'][i], cfg['exponent'][i])
                yield (i+1, left, right, (left+right)/2, math.sqrt(2*area))


BINS = tuple(cells())


@functools.lru_cache(maxsize=16)
def transfer(speed, cap):
    # gains already includes the four axle phases.
    return [(nu, amp, *gains(speed, 1/nu)) for _, _, end, nu, amp in BINS
            if end <= cap+1e-12 and speed*end <= cfg['max_Hz']+1e-12]


def track(seed, speed, position, cap=0.3, offset=0.):
    assert speed > 0 and cap in (0.3, cfg['common_cap_cpm'])
    rng = random.Random(seed)
    modes = []
    for nu, amp, heave, lt in transfer(speed, cap):
        profile = cmath.rect(amp, PI2*(rng.random()+nu*position))
        modes.append((PI2*nu*speed, profile*(heave+offset*lt/L), profile*lt/L))
    return modes


def harmonic(phase_deg):
    z, lt = gains(10, 8)
    a = cmath.rect(.001, math.radians(phase_deg)-cmath.phase(z))
    return [(PI2*1.25, a*z, a*lt/L)]


def build(exe):
    subprocess.run(['clang++', '-O3', '-std=c++17', '-ffp-contract=off', '-Wall', '-Wextra',
                    str(HERE/'landing.cpp'), '-o', str(exe)], check=True)


def hardware(mount):
    passive = mount != 'B'
    mass = ac['mass_kg']/pad['aircraft_to_pad_mass']
    w = PI2 * 1.25 * 100 / int(mount[1:3]) if passive else 0.
    zeta = int(mount[4:])/100 if passive else 0.
    return mass, mass*w*w, 2*zeta*mass*w


KEYS = ('stop_s contact_s closing_m_s initial_s_m initial_sd_m_s '
        'cycle_N cycle_s first_N first_s release_s peak_N peak_s leg_N foot gear_mm '
        'az_m_s2 abs_az_m_s2 roll_rad pitch_rad returns min_mm max_mm min_R_N max_R_N '
        'energy_error stable_s short_stable_s strict_stable_s '
        'leg1_mm leg2_mm leg3_mm leg4_mm foot1_N foot2_N foot3_N foot4_N '
        'base_m base_rate_m_s base_pitch_rad base_pitch_rate_rad_s').split()


def solve(exe, modes, mount, descent, dt, horizon=16, mass=2.35, kg=2500, alpha=1/3,
          roll=0., pitch=0., ramp=0., trace=False, spacing=cfg['interpolation_s']):
    """Solve a natural approach. Angles in radians, ramp in seconds from own first strike."""
    assert __debug__ and min(descent, dt, mass, kg, horizon) > 0 and min(alpha, ramp) >= 0
    assert abs(round(horizon/dt)*dt-horizon) < 1e-9 and 0 < spacing <= .005
    source = [
        mass, ac['gravity_m_s2'], ac['a_m'], ac['bf_m'], ac['h_m'], ac['Ix_kg_m2'],
        ac['Iy_kg_m2'], kg, alpha, *hardware(mount), ac['gear_limit_m'],
        pad['extension_m'], pad['compression_m'], num['switch_bisections'], descent,
        roll, pitch, ramp, horizon, dt, spacing, int(trace), len(modes)]
    for w, b, theta in modes:
        source.extend((w, b.real, b.imag, theta.real, theta.imag))
    out = subprocess.run([str(exe)], input=' '.join(map(str, source)), text=True,
                         stdout=subprocess.PIPE, check=True).stdout.splitlines()
    status, feet, *values = out[-1].split()
    row = dict(status=status, first_feet=None if feet == '-' else feet)
    assert len(values) in (0, len(KEYS))
    for key, val in zip(KEYS, values or ['NA']*len(KEYS)):
        row[key] = None if val == 'NA' else float(val)
        if row[key] is not None:
            assert math.isfinite(row[key])
    if row['status'] == 'complete' and row['energy_error'] > num['balance_relative']:
        row['status'] = 'numerical'
    if row['status'] != 'complete':
        for k in KEYS[5:19]:
            row[k] = None
    if mount == 'B':
        for k in ('min_mm', 'max_mm', 'min_R_N', 'max_R_N'):
            row[k] = None
    events, samples = [], []
    for line in out[:-1]:
        label, *v = line.split()
        if label == 'E':
            events.append((int(v[0]), float(v[1])))
        else:
            assert label == 'T'
            samples.append(dict(zip(('time_s', 'force_N', 'stroke_mm', 'base_m', 'pitch_rad',
                                     'base_rate_m_s', 'base_acc_m_s2'), map(float, v))))
    return row, events, samples


def groups(events):
    result = []
    for foot, t in events:
        if not result or t-result[-1][0] > num['tie_s']:
            result.append((t, set()))
        result[-1][1].add(foot)
    return result


def gate(coarse, fine):
    x, y = coarse[0], fine[0]
    if x['status'] != 'complete' or y['status'] != 'complete' or x['returns'] != y['returns']:
        return False
    left, right = groups(coarse[1]), groups(fine[1])
    if len(left) != len(right) or any(a != b or abs(t-u) > num['event_s']
                                       for (t,a), (u,b) in zip(left, right)):
        return False
    for k in ['peak_N', 'cycle_N', 'first_N'] + [f'foot{i}_N' for i in range(1, 5)]:
        if abs(x[k]-y[k]) > max(1e-7, num['peak_relative']*y[k]):
            return False
    for k in ['min_mm', 'max_mm'] + [f'leg{i}_mm' for i in range(1, 5)]:
        if y[k] is not None and abs(x[k]-y[k]) > num['travel_m']*1000:
            return False
    return y['min_R_N'] is None or (x['min_R_N'] < 0) == (y['min_R_N'] < 0)
