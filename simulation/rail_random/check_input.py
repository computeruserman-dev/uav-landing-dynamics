"""Check the spatial spectrum, carrier, motion interpolant and deterministic controls."""
import csv
import math
import random
import numpy as np
import random_rail as rr

cfg = rr.cfg
seeds = random.Random(cfg['master_seed']).sample(range(2**31), 3)
fast = cfg['speeds_m_s'][1]
bands = [(10, .3), (10, .054), (fast, .054)]


def records(path):
    with (rr.ROOT/'data'/path/'runs.csv').open() as f:
        return list(csv.DictReader(f))


def regression(exe):
    pilot = records('rail_pilot')
    travel = records('rail_travel')
    checks = []
    for mount, modes, name in [('B', [], 'A'), ('C25D25', [], 'D'),
                               ('C40D10', rr.harmonic(0), 'C40D10_P000')]+[
            (unit, rr.harmonic(p), unit[0]+str(p)) for p in range(0, 360, 45)
            for unit in ('B', 'C25D25')]:
        results = []
        for dt in cfg['steps_s'][:2]:
            run = rr.solve(exe, modes, mount, 1., dt)
            results.append(run)
            row = run[0]
            diff = None
            if mount == 'C40D10':
                old = next(r for r in travel if r['run'] == name and float(r['step_s']) == dt)
                assert row['status'] == 'down' and row['peak_N'] is None
                assert abs(row['stop_s']-float(old['duration_s'])) < 1e-8
                assert abs(row['max_mm']-1000*float(old['stroke_max_m'])) < 1e-7
                assert abs(row['energy_error']-float(old['energy_error'])) < 1e-9
            elif name == 'D':
                assert abs(row['contact_s']) < 1e-12 and row['max_mm'] > 0
            else:
                old = next(r for r in pilot if r['run'] == name and float(r['step_s']) == dt
                           and r['planned_cycles'] == '20')
                diff = row['peak_N']-float(old['peak_N'])
                assert abs(diff) < 1e-6 and int(old['recontacts']) == row['returns']
                assert abs((row['max_mm'] or 0)-float(old['stroke_max_m'])*1000) < 1e-6
                assert abs(row['release_s']-float(old['first_end_s'])) < 1e-7
            checks.append(dict(reference=name, step_s=dt, peak_N=row['peak_N'],
                               difference_N=diff, stop_s=row['stop_s'], returns=row['returns']))
        assert name == 'C40D10_P000' or rr.gate(*results)
    for mount in cfg['mounts']:
        for speed, cap in bands:
            modes = rr.track(seeds[0], speed, 50, cap)
            u = rr.solve(exe, modes, mount, 1., .00025, trace=True)
            v = rr.solve(exe, modes, mount, 1., .00025, spacing=.0025)
            assert rr.gate(u,v)
            for sample in u[2][::257]:
                t = sample['time_s']+u[0]['contact_s']
                for j, key in enumerate(('base_m', 'base_rate_m_s', 'base_acc_m_s2')):
                    exact = sum(b*(1j*w)**j*np.exp(1j*w*t) for w, b, _ in modes).real
                    assert abs(exact-sample[key]) < [1e-11, 1e-9, 1e-6][j]
    return checks


def quality():
    """Finite 4096 m records at 0.5 m spacing for input diagnostics only."""
    edges = cfg['spatial_breaks_cpm']
    bins = np.array(rr.BINS)
    for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
        A, n = cfg['coefficient_mm'][i], cfg['exponent'][i]
        var = rr.variance(lo, hi, A, n)
        assert math.isclose(var, np.sum(bins[bins[:,0] == i+1,4]**2/2))
        # Independent log-grid quadrature in temporal Hz.
        for speed, _ in bands:
            f = np.geomspace(lo*speed, hi*speed, 10001)
            density = 1e-6*A*(f/speed)**(-n)/speed
            assert abs(np.trapezoid(density, f)/var-1) < 1e-7
    assert math.isclose(1e-6, (1/1000)**2)
    total = np.sum(bins[:,4]**2/2)
    x = np.arange(0, 4096, .5)
    nu = np.fft.rfftfreq(len(x), .5)
    out, modes = [], []
    for speed, cap in bands:
        coefficients = rr.transfer(speed, cap)
        for i, (f, amp, gain, lt) in enumerate(coefficients):
            _, left, right, _, _ = rr.BINS[i]
            modes.append(dict(speed_m_s=speed, cap_cpm=cap, bin_id=i, spatial_cpm=f,
                              width_cpm=right-left, amplitude_m=amp, gain=abs(gain),
                              pitch_gain_rad_m=abs(lt/rr.L), acceleration_gain_s2=abs(gain)*(f*math.tau*speed)**2))
        for seed in seeds:
            rng = random.Random(seed)
            signal = np.zeros((4,len(x)))
            expected = np.zeros(4)
            for (f, amp, gain, lt), (w,b,pitch) in zip(coefficients, rr.track(seed, speed, 0, cap)):
                y = amp*np.exp(1j*math.tau*rng.random())
                assert abs(b-y*gain)+abs(pitch-y*lt/rr.L) < 1e-12
                assert abs(np.exp(2j*math.tau*f*rr.L)*np.exp(-2j*w*rr.L/speed)-1) < 1e-12
                a = np.array([y, b, b*1j*w, -b*w*w])
                signal += (a[:,None]*np.exp(1j*math.tau*f*x)).real
                expected += abs(a)**2/2
            power = 2*abs(np.fft.rfft(signal[0])/len(x))**2
            power[0] = 0.
            power[-1] *= .5
            assert math.isclose(np.sum(power), signal[0].var())
            row = dict(speed_m_s=speed, cap_cpm=cap, seed=seed, bins=len(coefficients),
                       discarded_pct=100*(1-expected[0]/total), track_var_m2=expected[0],
                       sample_var_m2=signal[0].var())
            for j, key in enumerate(('track_m','base_m','velocity_m_s','acceleration_m_s2')):
                row['expected_'+key] = np.sqrt(expected[j])
                row['sample_'+key] = np.sqrt(np.mean(signal[j]**2))
            for j,(lo,hi) in enumerate(zip(edges,edges[1:])):
                row[f'band{j+1}_m2'] = sum(a*a/2 for f,a,_,_ in coefficients if lo<=f<hi)
                row[f'fft_band{j+1}_m2'] = power[(nu>=lo)&(nu<hi)].sum()
            out.append(row)
    return out,modes
