"""Collect the LaTeX master and the exact project PDFs it includes."""
import argparse
from pathlib import Path
import re
import zipfile


def package(target):
    folder = Path(__file__).resolve().parent
    master = folder / 'landing_progress.tex'
    text = master.read_text()
    figures = re.findall(r'\\chart(?:\[[^\]]*\])?\{([^{}]+\.pdf)\}', text)
    if not figures or len(figures) != text.count(r'\chart{') + text.count(r'\chart['):
        raise ValueError('Check the figure declarations in the report')
    files = [master] + [folder.parents[1] / 'pics' / f for f in sorted(set(figures))]
    sources = [(master.name if p == master else p.relative_to(folder.parents[1]).as_posix(),
                p.read_bytes()) for p in files]
    with zipfile.ZipFile(target, 'x') as bundle:
        for name, content in sources:
            entry = zipfile.ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, content, compress_type=zipfile.ZIP_DEFLATED)
    print(f'Archived {master.name} and {len(sources)-1} figure files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path, help='New ZIP path')
    package(parser.parse_args().target)
