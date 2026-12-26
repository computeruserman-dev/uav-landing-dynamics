"""Cross each H058 mixed arrival with the two missing thrust ramps."""
import argparse
import csv
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'simulation' / p) for p in ('rail_sensitivity', 'rail_random')]
import instrument
import random_rail as rr
import sample as s

BASE = ROOT / 'data/rail_sensitivity'
CFG = json.loads((ROOT / 'config/guide_capacity/design.json').read_text())
s.rr = rr


def mixed():
    """Require exact replay of every archived input before changing its ramp."""
    assert CFG['ramps_s'] == s.cfg['ramp_s'] and CFG['mounts'] == s.mounts
    with gzip.open(BASE / 'tasks.csv.gz', 'rt') as f:
        original = {r['task']: r for r in csv.DictReader(f) if r['stream'] == CFG['stream']}
    assert len(original) == CFG['arrivals']
    xs = [s.inputs(CFG['stream'], i) for i in range(CFG['arrivals'])]
    for x in xs:
        assert original[x['task']] == {k: '' if v is None else str(v) for k, v in x.items()}
    return xs


def run(out, workers):
    start = monotonic()
    todo = [dict(x, ramp=r) for x in mixed() for r in CFG['ramps_s'] if r != x['ramp']]
    out.mkdir()
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        s.exe = Path(tmp) / 'solve'
        instrument.build(rr, s.exe)
        runs, pairs = [], []
        for i, (x, result) in enumerate(zip(todo, pool.map(s.block, todo)), 1):
            for arr, batch in zip((runs, pairs), result):
                arr.extend(dict(task=x['task'], ramp_s=x['ramp'], **{k:v for k,v in row.items()
                                                                   if k != 'task'}) for row in batch)
            if i % 100 == 0:
                print(i, len(runs), round(monotonic()-start, 1), flush=True)
    assert len(pairs) == 6 * CFG['arrivals']
    s.table(out / 'runs.csv.gz', runs)
    s.table(out / 'pairs.csv.gz', pairs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    assert __debug__
    run(args.out, args.workers)
