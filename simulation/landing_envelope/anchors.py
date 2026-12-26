"""R2. Check the pinned archives and solve the transients in absolute coordinates."""
import argparse
import cmath
import csv
import math
import gzip
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from design import ROOT, approach, wave
from run import iter_stage, load_raw, write_csv


def old(path):
    with (ROOT / 'data' / path).open(newline='') as f:
        return list(csv.DictReader(f))


def replay(row, side):
    """Integrate all four feet and roll. The pad state is absolute, unlike RK4."""
    active = side == 'p'
    mass, pad, gravity = row['mass'], 4.7, 9.81
    rate = 2 * math.pi * 1.25 / (int(row['mount'][1:3]) / 100)
    stiffness = pad * rate**2
    damping = 2 * pad * rate * (int(row['mount'][4:]) / 100)
    a, b = .1191, .1208
    feet = ((a,b), (-a,b), (-a,-b), (a,-b))
    w, heave, pitch = wave(row['base'], row['phase'])
    surface = heave
    if active:
        # Absolute unloaded displacement transfer.
        kc = stiffness + 1j * w * damping
        surface = heave * kc / (kc - pad * w**2)
    V = row['V']
    tau = row['ms'] / 1000
    roots = []
    for x, _ in feet:
        phasor = surface + x * pitch
        assert V > w * abs(phasor)
        roots.append(brentq(lambda t: -V*t - (phasor*cmath.exp(1j*w*t)).real,
                            -2, 2, xtol=1e-15))
    tc = min(roots)
    contact = surface * cmath.exp(1j*w*tc)
    y0 = [-V*tc, -V, 0, 0, 0, 0, contact.real, -w*contact.imag]

    def rhs(t, state, samples=False):
        z, v, phi, vp, theta, vt, zp, u = state
        h = np.exp(1j*w*(tc+t)) if samples else cmath.exp(1j*w*(tc+t))
        Z, A = heave*h, pitch*h
        if not active:
            zp, u = Z.real, -w*Z.imag
        total = roll = moment = compression = 0.
        pos = np.maximum if samples else max
        for x, y in feet:
            d = pos(zp-z + x*(A.real-theta) + y*phi, 0.)
            q = u-v + x*(-w*A.imag-vt) + y*vp
            F = row['k'] * d * pos(1 + row['alpha'] * q, 0.)
            total += F
            roll -= y*F
            moment += x*F
            compression += d
        if samples:
            return total, compression, Z.real-zp
        net = -gravity*(min(t/tau, 1.) if tau else 1.)
        R = stiffness * (Z.real-zp) + damping * (-w*Z.imag-u)
        ap = (R-total)/pad if active else -w*w*Z.real
        return v, net+total/mass, vp, roll/.0308, vt, moment/.0354, u, ap

    # Include the thrust corner exactly. Inspect the responses every 25 us.
    t = np.arange(14001) * .000025
    states = np.empty((8, len(t)))
    left = 0.
    for end in ([tau] if tau else []) + [float(t[-1])]:
        sol = solve_ivp(rhs, (left, end), y0, method='DOP853', max_step=.0005,
                        rtol=1e-10, atol=1e-13, dense_output=True)
        assert sol.success
        take = (t>=left) & (t<=end)
        states[:, take] = sol.sol(t[take])
        left, y0 = end, sol.y[:, -1]
    F, D, s = rhs(t, states, True)
    troughs = np.where((D[1:-1]<D[:-2]) & (D[1:-1]<=D[2:]))[0]+1
    assert len(troughs) and np.max(abs(states[2]))<1e-10
    i = int(np.argmax(F))
    return {'tc': tc, 'Q': float(max(F[:troughs[0]+1])), 'P': float(F[i]),
            'P_s': float(t[i]), 'max_mm': float(1000*max(s)),
            'C_at_16p5ms': float(1000*s[660])}


def baselines():
    rail = next(t for t in old('rail_controls/factorial_pairs.csv')
                if t['run']=='V100_C25D25_P000')
    node = max((t for t in old('rail_controls/reference.csv') if t['kind']=='C'),
               key=lambda t: float(t['force_N']))
    assert float(node['force_N'])==float(rail['C_N'])
    out = {}
    for base, sides in [('stationary', 'AD'), ('rail_pitch', 'BC')]:
        out['B01_'+base] = {'reference': rail['run'],
                            'r_ref_P_N': float(rail[sides[0]+'_N']),
                            'p_ref_P_N': float(rail[sides[1]+'_N'])}
    for t in old('ship_landing/pairs.csv'):
        if t['family'] in ('S', 'H'):
            base = 'vessel_pitch' if t['family']=='S' else 'vessel'
            out['B02_%s_%03d' % (base, int(t['phase_deg']))] = {
                'reference': t['B']+' / '+t['C'],
                'r_ref_P_N': float(t['B_peak_N']), 'p_ref_P_N': float(t['C_peak_N']),
                'r_ref_returns': int(t['B_returns']), 'p_ref_returns': int(t['C_returns'])}
    for t in old('mount_heave/tables/pairs.csv'):
        if t['pair'] in ('target_0645','main_0626'):
            label = 'B03' if t['pair']=='target_0645' else 'B04'
            out[label] = {'reference': t['pair']}
            for side,code in (('r','B'), ('p','C')):
                for field,key in [('P_N','peak_N'), ('Q_N','cycle_N'), ('tc_s','contact_s'),
                                  ('q_m_s','closing_m_s'), ('returns','returns')]:
                    out[label][side+'_ref_'+field] = float(t[code+'_'+key])
    assert len(out)==20
    return out, float(node['stroke_mm'])


def prior_screen():
    primary = old('rail_controls/factorial_pairs.csv')
    assert len(primary)==288 and all(t['direction']=='lower' for t in primary)
    fixed = mixed = 0
    counts = {}
    for t in old('rail_sensitivity/stats/summary.csv'):
        if int(t['n']) != 1000:
            continue
        if t['stream']=='fixed':
            fixed += int(t['complete'])
        elif t['stream']=='mixed':
            mixed += int(t['complete'])
            counts[t['mount']] = int(t['eligible'])
    assert (fixed,mixed)==(3000,2996)
    assert counts=={'C20D10':666,'C25D25':692,'C20D50':646}
    relaxed = dict.fromkeys(counts, 0)
    with gzip.open(ROOT / 'data/rail_sensitivity/pairs.csv.gz', 'rt') as f:
        for t in csv.DictReader(f):
            if not t['task'].startswith('mixed_') or t['status']!='complete':
                continue
            passes = (float(t['C_peak_N'])<=200 and float(t['C_gear_mm'])<=20 and
                      float(t['C_max_mm'])<=25 and float(t['C_min_mm'])>=-20)
            relaxed[t['mount']] += int(passes)
    assert relaxed=={'C20D10':745, 'C25D25':692, 'C20D50':646}
    return dict(label='B05', reference='H057 and H058 with H073 offline replay (see legacy.md)',
                result='archive only', rail_pairs=len(primary), historical_complete=fixed+mixed,
                **counts, **{k+'_relaxed':v for k,v in relaxed.items()})


EXPLORATORY = {
    # Qr, Qp, Pr, Pp in N and the passive governing cycle.
    'B01_rail_pitch': (165.98874,134.69439,165.98874,134.69439,1),
    'B03': (62.51279,48.76146,62.91072,64.73816,2),
    'L01': (45.40406,31.96359,45.40406,40.28717,2),
    'L02': (41.46459,28.56758,41.46459,37.48847,2),
    'L03': (28.58086,27.47360,28.58086,31.48293,2),
    'L04': (17.49546,13.26707,34.51295,33.90573,3),
    'L05': (29.28382,8.61231,29.28382,31.71763,3),
}


def audit(work):
    historical, stroke = baselines()
    out = []
    rows = [*iter_stage(work,'anchors'), *iter_stage(work,'pilot')]
    assert len(rows)==len({r['label'] for r in rows})==50
    for row in rows:
        label = row['label']
        assert row['status']=='complete' and row['level']>=2
        line = {k:row[k] for k in ['label','pair_id','base','V','ms','phase','mount','window','dt',
                'r_id','p_id','r_Q','p_Q','r_P','p_P','G1','G','delta_N','comparison',
                'p_P_s','p_peak_episode','p_peak_cycle','cycle_10','cycle_50','cycle_100',
                'G1_50','G1_100','p_R_min','p_s_max_mm','r_returns','p_returns']}
        line.update(historical.get(label, {}))
        # Independently sampled results from the 25 us rerun of the
        # supplied exploratory program. Check loads before percentages.
        if label in EXPLORATORY:
            rq, pq, rp, pp, cycle = EXPLORATORY[label]
            line.update(ex_r_Q=rq, ex_p_Q=pq, ex_r_P=rp, ex_p_P=pp, ex_cycle=cycle)
            assert row['p_peak_episode']==1 and row['p_peak_cycle']==cycle
            for field in ('r_Q','p_Q','r_P','p_P'):
                assert abs(row[field]/line['ex_'+field]-1)<.001
            assert abs(row['G'] + 100*(pp/rp-1))<.001
        for side in 'rp':
            d = load_raw(work, row[side+'_id'])
            coarse = load_raw(work, row[side+'_previous'])
            a = approach(row, side)
            b = replay(row, side)
            assert abs(a['tc']-b['tc']) < 1e-11 and d['P_s']<.35
            assert abs(d['P_s']-b['P_s'])<=.000025
            assert d['P']==row[side+'_P'] and d['Q']==row[side+'_Q']
            for field in ['Q','P']:
                assert abs(b[field]-d[field]) < .001
            k = side+'_'
            q = a['q'+a['first_feet'][0]]
            line.update({k+'tc_s': a['tc'], k+'actual_deg': a['psi'], k+'closing_m_s': q,
                         k+'first_feet': a['first_feet'],
                         k+'prev_node_N': coarse['P_node'],k+'node_N': d['P_node'],
                         k+'ind_Q_N': b['Q'], k+'ind_P_N': b['P'],
                         k+'ind_t_s': b['P_s'], k+'residual_J': d['energy_J']})
            if label in historical:
                node = coarse['P_node'] if label.startswith('B01') else d['P_node']
                assert abs(node-line[k+'ref_P_N'])<.001
                if label.startswith('B01'):
                    assert abs(node-line[k+'ref_P_N'])<1e-7
                    if side=='p' and row['base']=='rail_pitch':
                        assert abs(b['C_at_16p5ms']-stroke)<1e-6
                        line['ref_16p5_mm'] = stroke
                        line['ind_16p5_mm'] = b['C_at_16p5ms']
                        line['peak_stroke_mm'] = d['s_at_P_mm']
                else:
                    assert d['returns']==line[k+'ref_returns']
                if label in ('B03','B04'):
                    assert abs(d['Q']-line[k+'ref_Q_N'])<.001
                    assert abs(a['tc']-line[k+'ref_tc_s'])<1e-10
                    assert abs(a['q1']-line[k+'ref_q_m_s'])<1e-10
            if side=='p':
                c = d['cycles'][0]
                line['drop_mm'] = c[6]-c[8]
        line['result'] = 'archive and independent' if label in historical else 'independent transient'
        out.append(line)
    out.append(prior_screen())
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work', type=Path)
    ap.add_argument('out', type=Path)
    args = ap.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    write_csv(args.out / 'anchor_audit.csv', audit(args.work))
