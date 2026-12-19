"""Regression tests for the H045 saved-state audit. Use only temporary copies."""
import csv
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import audit_states as audit

DATA = audit.ROOT/'data/n4/states'
COARSE, FINE = '91.5_C0111_2', '91.5_C0111_3'
CASES = [
    ('runs', COARSE, 'first_N', 'NaN'),
    ('runs', FINE, 'end_rate_m_s', 'inf'),
    ('replay', FINE, 'first_N', 'NaN'),
    ('replay', FINE, 'max_m', 'NaN'),
    ('replay', FINE, 'switches_s', '0.5210276151477252|NaN'),
    ('work', FINE, 'coarse_transfer_J', '-inf'),
    ('trace', FINE, 'gear_m', 'NaN'),
    ('runs', COARSE, 'first_s', '-1'),
    ('runs', FINE, 'first_s', '0.2'),
    ('runs', FINE, 'stroke_peak_s', '-1'),
    ('runs', COARSE, 'stroke_peak_s', '41'),
    ('runs', FINE, 'stroke_peak_s', '0.14'),
    ('replay', FINE, 'peak_s', '2'),
    ('runs', COARSE, 'reaction_N', '7.12'),
    ('runs', FINE, 'reaction_N', '60'),
    ('replay', FINE, 'reaction_N', '7.11'),
    ('replay', FINE, 'reaction_N', '7.17'),
]


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for path in DATA.iterdir():
            if path.is_file():
                copyfile(path, folder/path.name)
        out = folder/'baseline'
        audit.main(folder, out)
        for path in (DATA/'tables').glob('*.csv'):
            assert path.read_bytes() == (out/path.name).read_bytes(), path
        for table, name, key, value in CASES:
            path = folder/(table+'.csv')
            rows = audit.read(path)
            row = next(r for r in rows if r['run'] == name)
            assert key in row and row[key] != value
            row[key] = value
            with path.open('w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=list(row))
                writer.writeheader()
                writer.writerows(rows)
            try:
                audit.main(folder, folder/'unexpected')
            except AssertionError:
                copyfile(DATA/path.name, path)
            else:
                raise AssertionError((table, name, key, value))
    print('Rejected', len(CASES), 'altered state archives.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    main()
