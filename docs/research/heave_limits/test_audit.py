"""Negative tests on disposable copies, including changes with updated hashes."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import audit as a


def reject(case, name, row_id, key, replacement):
    source = a.root/'data/heave_limits'
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)/'data'
        folder.mkdir()
        for p in source.iterdir():
            if p.is_file():
                shutil.copyfile(p, folder/p.name)
        manifest = folder/'inputs.json'
        values = json.loads(manifest.read_text())
        for file in ([name] if name else ['samples.csv', 'runs.csv']):
            table = folder/file
            rows = a.read(table)
            if name:
                row = next(r for r in rows if (r.get('run_id') or r.get('pair')) == row_id)
                assert row[key] != replacement
                row[key] = replacement
            else:
                assert any(r['pair'] == row_id for r in rows)
                rows = [r for r in rows if r['pair'] != row_id]
            table.unlink()
            a.write(table, rows)
            if file in values['outputs']:
                values['outputs'][file] = a.digest(table)
        manifest.write_text(json.dumps(values))
        try:
            a.rebuild(folder, folder/'tables')
        except (AssertionError, ValueError):
            print('Rejected', case)
        else:
            raise AssertionError(case)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    sample = 'S10_P91.5_C_1'
    for case, key, value in [
        ('nonfinite', 'energy_relative', 'NaN'),
        ('infinite', 'max_R_N', 'inf'),
        ('incorrect units', 'step_s', '0.0625'),
        ('duplicate', 'run_id', 'S10_P91.5_B_1'),
        ('mismatch', 'phase_deg', '90'),
        ('late peak', 'peak_s', '401'),
        ('missing reaction', 'reaction_N', ''),
    ]:
        reject(case, 'runs.csv', sample, key, value)
    rows = a.read(a.root/'data/heave_limits/runs.csv')
    negative = next(r for r in rows if r['reaction_N'] and float(r['reaction_N']) < 0)
    reject('unsigned reaction', 'runs.csv', negative['run_id'], 'reaction_N', negative['reaction_N'][1:])
    stopped = next(r for r in rows if r['stop'])
    reject('stop ranked complete', 'runs.csv', stopped['run_id'], 'status', 'complete')
    reject('false reduction', 'samples.csv', 'S10_P91.5', 'label', 'lower')

    reject('omitted stop transition', None, 'S13_P277.5', None, None)
    for key, value in [('end_s', 'nan'), ('end_s', '0.1'), ('peak_s', 'inf'),
                       ('peak_s', '1.1'), ('peak_s', '0.102'), ('episode', '2'),
                       ('peak_change', 'nan'), ('peak_change', '0.0003'),
                       ('energy_relative', '-0.01')]:
        reject('replay '+key+' '+value, 'replay.csv', sample, key, value)
    reject('rigid guide', 'replay.csv', 'S10_P91.5_B_1', 'min_R_N', '10')
