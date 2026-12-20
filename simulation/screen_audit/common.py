"""Shared I/O and primary inputs for the mixed-arrival audit."""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Enable assertions")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT / 'data/rail_sensitivity'
CONFIG = json.loads((ROOT / 'config/screen_audit/audit.json').read_text())
DESIGN = json.loads((ROOT / 'config/rail_sensitivity/design.json').read_text())
LIMITS = DESIGN['limits']
MOUNTS = DESIGN['mounts']
MODELS = ('linear', 'rotated')
sys.path[:0] = [str(ROOT / 'simulation' / name) for name in ('rail_random', 'rail_sensitivity')]
import random_rail as rr
import sample

sample.rr = rr


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt', newline='') as src:
        yield from csv.DictReader(src)


def archive(model, table):
    assert model in MODELS
    folder = ARCHIVE if model == 'linear' else ARCHIVE / 'geometry'
    for row in read(folder / (table + '.csv.gz')):
        if row['task'].startswith('mixed_'):
            yield row


def save(path, rows):
    rows = list(rows)
    with path.open('x', newline='') as dst:
        w = csv.DictWriter(dst, rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def margins(row):
    return {k: (float(row[k]) - v) * (1 if k.startswith('min') else -1)
            for k, v in LIMITS.items()}


def selected(model):
    """Flag unresolved numerical tasks, small grid margins and separate absolute bands."""
    runs = {}
    for r in archive(model, 'runs'):
        runs.setdefault((r['task'], r['mount']), []).append(r)
    chosen = {}
    for p in archive(model, 'pairs'):
        t, m = p['task'], p['mount']
        reasons = []
        if p['status'] == 'numerical':
            reasons.append('numerical')
        elif p['status'] == 'complete':
            a, b = map(margins, runs[t, m][-2:])
            reasons += ['step_' + k for k in b if abs(b[k]) <= abs(b[k] - a[k])]
            reasons += ['band_' + k for k, d in CONFIG['absolute_bands'].items() if abs(b[k]) <= d]
        if reasons:
            chosen.setdefault(t, []).extend(m + '_' + s for s in reasons)
    for row in read(ARCHIVE / 'attitude/choices.csv'):
        if row['linear_choice'] == 'C25D25' and row['finite_choice'] == 'C20D10':
            chosen.setdefault(row['task'], []).append('C20D10_geometry_switch')
    return chosen, runs
