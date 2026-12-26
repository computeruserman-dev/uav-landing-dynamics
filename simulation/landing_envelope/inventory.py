"""Seal the completed archive or verify every named and unnamed file offline."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ['simulation/landing_envelope', 'docs/research/landing_envelope']


def digest(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(2**20), b''):
            h.update(block)
        return h.hexdigest()


def inventory(folder, write):
    scripts = {p.relative_to(ROOT).as_posix(): digest(p)
               for topic in SOURCES for p in sorted((ROOT / topic).rglob('*'))
               if p.suffix in {'.cpp', '.py'}}
    inventory_path = folder / 'analysis.json'
    if write:
        for name in ('choices.csv','max_drift.csv','verified.csv','work_checks.csv','withheld.csv',
                     'selection.csv','windows.csv','trace_index.csv','transient.csv.gz'):
            assert (folder / 'tables' / name).stat().st_size > 0, name
        with inventory_path.open('x') as f:
            json.dump(scripts, f, indent=2, sort_keys=True)
            f.write('\n')
    assert json.loads(inventory_path.read_text()) == scripts
    dest = folder / 'SHA256SUMS'
    content = [f'{digest(p)}  {p.relative_to(folder).as_posix()}\n'
               for p in sorted(folder.rglob('*')) if p.is_file() and p != dest]
    if write:
        with dest.open('x') as f:
            f.writelines(content)
    assert dest.read_text() == ''.join(content)
    print(len(content), 'archive entries,', len(scripts), 'source hashes verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--write', action='store_true', help='only in a new output directory')
    opt = parser.parse_args()
    inventory(opt.folder, opt.write)
