"""Bundle the journal float examples and their exact vector assets."""
import argparse
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def placements():
    text = (HERE / 'placements.tex').read_text(encoding='utf-8')
    rows = re.findall(r'\\Landing(Wide|Column)\{([\w/]+)\}\{', text)
    if len(rows) != 11 or len({name for _, name in rows}) != len(rows):
        raise ValueError('Expected eleven distinct figures')
    return rows


def package(target):
    files = {name: HERE / name for name in
             ['figure_proof.tex', 'journal_floats.tex', 'placements.tex']}
    for _, name in placements():
        key = 'pics/' + name + '.pdf'
        files[key] = ROOT / key
    with ZipFile(target, 'x') as bundle:
        for name, path in sorted(files.items()):
            entry = ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
    print(f'Archived {len(files)} files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path, help='New ZIP path')
    package(parser.parse_args().target)
