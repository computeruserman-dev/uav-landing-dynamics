"""Replay selected four-system tasks with independent observation of step interiors."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from common import CONFIG, HERE, MODELS, MOUNTS, rr, sample, save, selected
import geometry
import instrument

FIELDS = ('probe_peak_N probe_peak_s probe_gear_mm probe_gear_s '
          'probe_min_R_N probe_min_R_s probe_max_mm probe_max_s probe_min_mm probe_min_s').split()


def observe(source):
    add = (HERE / 'interior.inc').read_text().replace(
        'FRACTIONS', ','.join(map(str, CONFIG['interior_fractions'])))
    changes = [
        ('    Stable stable,shorter,stricter;', '''
    double top=-1e10, bottom=1e10, lowest=1e10, high=0, deep=0;
    double topTime=0, bottomTime=0, lowTime=0, highTime=0, deepTime=0;
    ''' + add + '\n    Stable stable,shorter,stricter;'),
        ('            work+=elapsed', '            inspect(p,q,elapsed,t-elapsed);\n            work+=elapsed'),
        ('        if(p.force>peak)', '''
        if(p.force>high){high=p.force;highTime=t;}
        for(double g:p.gap) if(-g>deep){deep=-g;deepTime=t;}
        if(p.force>peak)'''),
        ('    printf("\\n");', '''
    for(double v:{high,highTime,1000*deep,deepTime,lowest,lowTime,1000*top,topTime,
                  1000*bottom,bottomTime}) print(v);
    printf("\\n");''')]
    for old, new in changes:
        assert source.count(old) == 1
        source = source.replace(old, new)
    return source


def entry(r):
    row = {k: float(r[k]) if r[k] else None for k in rr.KEYS if k not in FIELDS}
    return dict(row, status=r['status']), json.loads(r['events']), []


def task_block(model, task, flags, runs):
    x = sample.inputs('mixed', int(task.split('_')[1]))
    records = []
    for m in MOUNTS:
        a, b = runs[task, m][-2:]
        previous = entry(a)
        for level in range(CONFIG['halvings'] + 1):
            dt = float(b['dt_s']) / 2**level
            new = sample.solve(x, dt, m)
            r, ev, _ = new
            gate = sample.valid(previous, new)
            if level == 0:
                assert str(gate) == b['gate'] and r['status'] == b['status']
                assert json.loads(b['events']) == [list(pair) for pair in ev]
                for k, v in entry(b)[0].items():
                    if k not in ('peak_roll_rad', 'peak_pitch_rad'):
                        assert r[k] == v, (model, task, m, k, v, r[k])
            if m == 'B':
                for k in FIELDS[4:]:
                    r[k] = None
            if r['status'] != 'complete':
                for k in FIELDS + instrument.ANGLES:
                    r[k] = None
            records.append(dict(model=model, task=task, mount=m, selection='|'.join(flags),
                                level=level, dt_s=dt, gate=gate, **r,
                                events=json.dumps(ev, separators=(',', ':'))))
            previous = new
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    allrows = []
    with TemporaryDirectory() as d:
        for model in MODELS:
            sample.exe = Path(d) / model
            assert rr.KEYS[-1] == 'base_pitch_rate_rad_s'
            instrument.build(rr, sample.exe, lambda src:
                             observe(src if model == 'linear' else geometry.geometry(src)))
            rr.KEYS.extend(FIELDS)
            chosen, runs = selected(model)
            print(model, len(chosen), 'blocks', sorted(chosen), flush=True)
            with ThreadPoolExecutor(2) as pool:
                for rows in pool.map(lambda t: task_block(model, t, chosen[t], runs), sorted(chosen)):
                    allrows.extend(rows)
            del rr.KEYS[-len(FIELDS)-len(instrument.ANGLES):]
    save(args.output, allrows)
    print(len(allrows), 'histories with events and interior extrema')


if __name__ == '__main__':
    main()
