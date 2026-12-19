"""Run with python3 -B docs/research/touchdown_restart/test_audit.py."""
import csv
import json
from math import isclose
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

import audit

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT/'data/touchdown_restart'
# Keep the sign of altered reactions so a sign check alone cannot pass these tests.
CASES = [
    ('runs', '91.5_B_C10_2', 'end_load_N', 'nan'),
    ('runs', '91.5_B_C10_3', 'end_stroke_m', '-inf'),
    ('replay', '91.5_B_C10_3', 'peak_N', 'inf'),
    ('replay', '91.5_B_C10_3', 'min_m', 'nan'),
    ('runs', '91.5_B_C10_2', 'stroke_peak_s', '41'),
    ('runs', '91.5_B_C10_3', 'stroke_peak_s', '-1'),
    ('runs', '91.5_B_B_3', 'stroke_peak_s', '0.1'),
    ('runs', '91.5_B_C10_2', 'reaction_N', '12'),
    ('runs', '91.5_B_C10_3', 'reaction_N', '12'),
    ('replay', '91.5_B_C10_3', 'reaction_N', '12'),
    ('replay', '93_B_C10_3', 'reaction_N', '-12'),
    ('replay', '91.5_B_B_3', 'margin_m', '0.020'),
]


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    limit = json.loads((ROOT/'config/rail_pilot/benchmark.json').read_text())['aircraft']['gear_limit_m']
    rigid = [r for r in rows(SOURCE/'replay.csv') if r['kind'] == 'B']
    assert len(rigid) == 5
    for r in rigid:
        assert isclose(float(r['margin_m']), limit-float(r['gear_m']),
                       abs_tol=1e-12, rel_tol=0), r['run']
    with TemporaryDirectory() as tmp:
        tables = Path(tmp)/'tables'
        audit.main(SOURCE, tables)
        for expected in (SOURCE/'tables').glob('*.csv'):
            assert (tables/expected.name).read_bytes() == expected.read_bytes(), expected.name

    for table, run, field, value in CASES:
        with TemporaryDirectory() as tmp:
            folder = copytree(SOURCE, Path(tmp)/'copy')
            path = folder/(table+'.csv')
            records = rows(path)
            target, = (r for r in records if r['run'] == run)
            assert target[field] != value
            target[field] = value
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator='\n')
                writer.writeheader()
                writer.writerows(records)
            try:
                audit.main(folder, Path(tmp)/'tables')
            except (AssertionError, ValueError):
                continue
            raise AssertionError(f'Accepted {table} {run} {field}={value}')
    print(f'Checked {len(rigid)} rigid margins and rejected {len(CASES)} altered archives.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    main()
