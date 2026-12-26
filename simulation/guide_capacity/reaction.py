"""Replay the C20D10 additions and sample the three terms in the guide reaction."""
import argparse
import csv
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from paired import BASE, CFG, instrument, mixed, rr, s
import geometry

EXTRA = ['minimum_s', 's_m', 'ds_m_s', 'force_N', 'feet', 'gap_m', 'max_down_s']
TRACE = ['time_s', 'force_N', 's_m', 'ds_m_s', 'feet', 'gap_m', 'reaction_N']


def log_minimum(source):
    """Only change the output stream and attach read-only state observers."""
    edits = [
        ('double compression[4]', 'double tm=0,sm=0,vm=0,fm=0,nm=0,gm=0,tmax=0;\n    double compression[4]'),
        ('smin=min(smin,p.u[3]);', 'if(p.u[3]>smax) tmax=t;\n        smin=min(smin,p.u[3]);'),
        ('Rmin=min(Rmin,R);', '''if (R<Rmin) {
            tm=t; sm=p.u[3]; vm=p.u[7]; fm=p.force; nm=engaged;
            gm=*min_element(p.gap,p.gap+4);
        }
        if (L.trace && t<=.4) {
            printf("T");
            for(double value:{t,p.force,p.u[3],p.u[7],double(engaged),
                    *min_element(p.gap,p.gap+4),R}) print(value);
            puts("");
        }
        Rmin=min(Rmin,R);'''),
        ('if(L.trace && (t<=.4 || j%20==0 || stop!=missing))', 'if(false)'),
        ('peakRoll,peakPitch})print(v);', 'peakRoll,peakPitch,tm,sm,vm,fm,nm,gm,tmax})print(v);')]
    for old, new in edits:
        assert source.count(old) == 1
        source = source.replace(old,new)
    return source


def selected(geom):
    source = BASE if geom == 'linear' else BASE / 'geometry'
    with gzip.open(source / 'pairs.csv.gz', 'rt') as f:
        rows = [r for r in csv.DictReader(f) if r['task'].startswith('mixed_')
                and r['status']=='complete' and r['mount']=='C20D10'
                and float(r['C_min_R_N']) < 0 and float(r['C_min_mm']) >= -20
                and float(r['C_max_mm']) <= 25 and float(r['C_peak_N']) <= 200
                and float(r['C_gear_mm']) <= 20]
    return sorted(rows, key=lambda r: (-float(r['C_min_R_N']), r['task']))


def components(stroke, rate):
    m, k, c = rr.hardware('C20D10')
    return dict(weight_N=m*rr.ac['gravity_m_s2'], spring_N=k*stroke, damper_N=c*rate)


def sample(x, geom, pair, trace):
    rows, previous = [], None
    dt = float(pair['dt_s'])
    traces = []
    for level in range(3):
        step = dt / (2**level)
        result = s.solve(x, step, 'C20D10', trace and level == 0)
        r, events, values = result
        if level == 0:
            assert r['status']=='complete'
            for key in ['peak_N', 'min_R_N', 'min_mm', 'max_mm', 'max_R_N', 'gear_mm']:
                assert abs(float(pair['C_'+key])-r[key])<1e-9
            # random_rail.solve transports exactly seven columns, here with the
            # instrumented meanings specified in TRACE.
            for v in values:
                point = dict(zip(TRACE,v.values()))
                traces.append(dict(geometry=geom, task=x['task'], **point,
                                   **components(point['s_m'],point['ds_m_s'])))
        t = r['minimum_s']
        strikes = [u for foot,u in events if foot>0 and u>t]
        after = [u for foot,u in events if foot<0 and u<=t]
        counts = sum(1 if foot>0 else -1 for foot,u in events if u<=t)
        assert counts==r['feet']
        terms = components(r['s_m'],r['ds_m_s'])
        assert abs(sum(terms.values())-r['min_R_N']) < 1e-9
        rows.append(dict(geometry=geom,task=x['task'],ramp_s=x['ramp'],dt_s=step,level=level,
                         status=r['status'],gate=None if previous is None else s.valid(previous,result),
                         **{k:r[k] for k in EXTRA + ['min_R_N','release_s','peak_N','peak_s','max_mm',
                                                    'min_mm','gear_mm','energy_error']},
                         **terms, last_foot_release_s=max(after,default=None),
                         next_strike_s=min(strikes,default=None), events=json.dumps(events,separators=(',',':'))))
        previous = result
    return rows, traces


def controls(data, out):
    """Use the same donors at both shorter ramps when the paired gate passed."""
    xs = {x['task']:x for x in mixed()}
    donors = [p['task'] for p in selected('linear')]
    middle = donors[len(donors)//2]
    with gzip.open(data / 'pairs.csv.gz', 'rt') as f:
        rows = [r for r in csv.DictReader(f) if r['task'] in donors and
                r['status']=='complete' and r['mount']=='C20D10']
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        s.exe = Path(tmp) / 'linear'
        instrument.build(rr,s.exe,log_minimum)
        rr.KEYS.extend(EXTRA)
        def replay(pair):
            x = dict(xs[pair['task']],ramp=float(pair['ramp_s']))
            return sample(x,'linear',pair,x['task']==middle)
        records, histories = [], []
        for (result, trace),pair in zip(pool.map(replay,rows),rows):
            records.extend(result)
            histories.extend(dict(ramp_s=pair['ramp_s'],**point) for point in trace)
        del rr.KEYS[-len(EXTRA):]
    s.table(out / 'controls.csv.gz',records)
    s.table(out / 'control_history.csv.gz',histories)
    print(len(rows),'additional short-ramp controls')


def run(out):
    xs = {x['task']:x for x in mixed()}
    all_rows, histories = [], []
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as pool:
        for geom in CFG['geometry']:
            s.exe = Path(tmp) / geom
            variant = log_minimum if geom=='linear' else lambda text: log_minimum(geometry.geometry(text))
            instrument.build(rr,s.exe,variant)
            rr.KEYS.extend(EXTRA)
            targets = selected(geom)
            centre = len(targets)//2
            def replay(item):
                i,p = item
                return sample(xs[p['task']], geom, p, i==centre)
            for rows, traces in pool.map(replay, enumerate(targets)):
                all_rows.extend(rows)
                histories.extend(traces)
            del rr.KEYS[-len(EXTRA):]
            print(geom, len(targets), targets[centre]['task'], flush=True)
    s.table(out / 'reactions.csv.gz', all_rows)
    s.table(out / 'history.csv.gz', histories)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--controls',type=Path,help='read crossed results and only replay shorter ramps')
    assert __debug__
    args = parser.parse_args()
    if args.controls:
        controls(args.controls,args.out)
    else:
        run(args.out)
