"""Verify that a valid pilot passes before testing five independent faults."""
import contextlib
import csv
import gzip
import io
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from audit import audit


def corrupt(folder, table, field, value):
    path = folder / (table+'.csv.gz')
    with gzip.open(path, 'rt', newline='') as f:
        sample = list(csv.DictReader(f))
    assert sample[0][field] != value
    sample[0][field] = value
    with gzip.open(path, 'wt', newline='') as f:
        writer = csv.DictWriter(f, sample[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(sample)


def main(pilot, work):
    audit(pilot, work/'positive', True)
    for table, column, value in [('pairs', 'G', '123'), ('pairs', 'eligible', 'False'),
                                 ('cycles', 'peak_N', '999'), ('runs', 'energy_rel', '999'),
                                 ('events', 'after', '0')]:
        trial = work / column
        shutil.copytree(pilot, trial)
        corrupt(trial, table, column, value)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                audit(trial, trial/'result', True)
        except AssertionError:
            print('Rejected altered', table, column)
        else:
            raise RuntimeError('Failed to detect altered '+table+' '+column)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        sys.exit('Use python3 -B test_audit.py PATH_TO_PILOT_EXPORT with assertions enabled.')
    with TemporaryDirectory() as fresh:
        main(Path(sys.argv[1]), Path(fresh))
