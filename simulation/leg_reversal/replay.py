"""Re-integrate signed compression, test a frozen-coefficient approximation and tabulate events."""
import argparse
from collections import Counter
from math import exp, isclose, pi, radians, sqrt
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from run import FLAGS, HERE, U, cfg, m, num, read, write

SOURCE = HERE/'transient.cpp'
FIELDS = ('cycle_N peak_N peak_s episode crest_s x1_m drive_m_s2 valley_s x2_m valley_acc_m_s2 '
          'next_crest_s second_N peak_pad_m_s peak_aircraft_m_s peak_closing_m_s pad_up_s').split()
TRACE = ('elapsed_s force_N x_m closing_m_s pad_m_s aircraft_m_s s_m u_m_s relative_acc_m_s2').split()


def predict(job, values):
    """At first maximum, hold forcing and effective viscous coefficient fixed."""
    inv = 1/m.m + (1/m.mp if job['kind']=='C' else 0.)
    wn2 = 4*float(job['per_leg_N_m'])*inv
    x = values['x1_m']
    a = values['drive_m_s2']
    gamma = wn2*x*float(job['alpha_s_m'])/2
    assert x>0 and values['crest_s']>0 and gamma**2<wn2 and a<wn2*x
    delay = pi/sqrt(wn2-gamma**2)
    xhat = a/wn2 - (x-a/wn2)*exp(-gamma*delay)
    return xhat, delay


def replay(exe, data, step, trace_id):
    inputs = []
    for name, s in data.items():
        record = [name, m.m, m.mp, m.g, 4*int(s['per_leg_N_m']), s['alpha_s_m'], s['K_N_m'],
                  s['c_N_s_m'], U, m.w, radians(float(s['base_deg'])), step,
                  cfg['transient_check_s'], cfg['trace_s'] if name==trace_id else 0, 0.,
                  s['closing_m_s'], s['s_m'], s['u_m_s']]
        inputs.append(' '.join(map(str,record)))
    output = subprocess.check_output([str(exe)], text=True, input='\n'.join(inputs)+'\n')
    trace, history = [], {}
    for line in output.splitlines():
        tag, name, *raw = line.split()
        values = list(map(float, raw))
        if tag == 'T':
            assert name==trace_id and len(values)==len(TRACE)
            trace.append(dict(history=name, **dict(zip(TRACE,values))))
            continue
        assert tag=='R' and len(values)>=len(FIELDS)
        row = dict(zip(FIELDS,values))
        x, delay = predict(data[name], row)
        times = values[len(FIELDS):]
        if row['valley_s']>0:
            assert row['x2_m'] > num['open_m'] and row['valley_acc_m_s2']>0
            assert row['valley_s']>row['crest_s'] and (not times or times[0]>row['valley_s'])
        else:
            assert times and times[0]>row['crest_s']
            for key in ('valley_s','x2_m','valley_acc_m_s2','next_crest_s','second_N'):
                row[key]=None
        assert abs(x)>num['open_m']
        history[name]=dict(history=name, **row, frozen_min_m=x, frozen_delay_s=delay,
                           predicted=int(x>0), recompressed=int(row['valley_s'] is not None),
                           switches_s='|'.join(map(str,times)))
    assert list(data)==list(history)
    return trace, history


def switches(row):
    return [float(x) for x in row['switches_s'].split('|') if x and float(x)<=cfg['transient_check_s']]


def run(folder):
    design = {r['history']:r for r in read(folder/'settings.csv')}
    runs = {r['history']:r for r in read(folder/'runs.csv') if float(r['step_us'])==cfg['steps_us'][-1]}
    pairs = read(folder/'pairs.csv')
    assert all(r['status']=='complete' for r in pairs)
    trace_id, = [r['C'] for r in pairs if r['group']=='reference' and float(r['per_leg_N_m'])==m.kg]
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'transient'
        subprocess.run([*FLAGS, str(SOURCE), '-o', str(exe)], check=True)
        _, coarse = replay(exe, design, cfg['steps_us'][-1]*1e-6, None)
        trace, fine = replay(exe, design, cfg['steps_us'][-1]*.5e-6, trace_id)
    for name,r in fine.items():
        a,b = runs[name],coarse[name]
        assert float(a['peak_s']) < cfg['transient_check_s']
        assert float(a['episode'])==b['episode']==r['episode']
        assert len(switches(a))==len(switches(b))==len(switches(r)), name
        assert b['recompressed']==r['recompressed'] and b['predicted']==r['predicted'], name
        errors, load_errors = [], []
        for other in (a,b):
            errors.append(abs(float(other['peak_s'])-r['peak_s']))
            errors.extend(abs(x-y) for x,y in zip(switches(other),switches(r)))
            load_errors.extend(abs(float(other[k])/r[k]-1) for k in ('cycle_N','peak_N'))
        for field in ('crest_s','valley_s','next_crest_s','pad_up_s'):
            if r[field] is not None:
                errors.append(abs(r[field]-b[field]))
        assert max(errors)<=num['event_s'] and max(load_errors)<=num['peak_relative'], name
        r.update(max_time_error_s=max(errors), max_force_relative=max(load_errors))
    write(folder/'trace.csv', trace)
    write(folder/'replay.csv', list(fine.values()))
    counts=[]
    for stage in ('grid','holdout','fixed_product','restart','rate'):
        subset=[row for row in pairs if row['group'] in
                (('reference','map') if stage=='grid' else [stage])]
        outcomes=Counter(p['peak_label'] for p in subset)
        score=Counter((fine[p['C']]['predicted'],fine[p['C']]['recompressed']) for p in subset)
        amplified=[p for p in subset if p['peak_label']=='higher']
        second=[p for p in amplified if fine[p['C']]['recompressed']
                and isclose(fine[p['C']]['second_N'],fine[p['C']]['peak_N'])]
        counts.append(dict(group=stage, pairs=len(subset), lower=outcomes['lower'],
                           undecided=outcomes['undecided'], higher=len(amplified),
                           positive_R_higher=sum(float(p['C_reaction_N'])>0 for p in amplified),
                           second_peak_higher=len(second),
                           TP=score[1,1], FP=score[1,0], FN=score[0,1], TN=score[0,0]))
    write(folder/'summary.csv', counts)
    print(len(fine), 'relative-coordinate checks,', len(trace), 'trace rows')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
