"""Package the two English chapters and the exact figure PDFs they use."""
import argparse
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def package(target):
    here = Path(__file__).resolve().parent
    sources = {}
    pending = ['landing_response']
    while pending:
        name = pending.pop() + '.tex'
        if name in sources:
            continue
        text = (here / name).read_text(encoding='utf-8')
        sources[name] = text.encode('utf-8')
        pending.extend(re.findall(r'\\input\{([a-z0-9_]+)\}', text))
        figures = re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([\w/]+\.pdf)\}', text)
        if len(figures) != text.count(r'\includegraphics'):
            raise ValueError(f'Check figure paths in {name}')
        for figure in figures:
            path = 'pics/' + figure
            sources[path] = (here.parents[1] / path).read_bytes()

    with ZipFile(target, 'x') as bundle:
        for name, content in sorted(sources.items()):
            entry = ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, content, compress_type=ZIP_DEFLATED)
    print(f'Archived {len(sources)} files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path, help='New ZIP path')
    package(parser.parse_args().target)
