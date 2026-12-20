"""Verify the plotted text in the actual IEEEtran proof or float-only PDF."""
import argparse
from collections import Counter
from pathlib import Path

import pdfplumber

from package import ROOT, placements

# TeX points to PDF points. Check both width and origin after inclusion.
COLUMN = 252 * 72 / 72.27
FULL = 516 * 72 / 72.27
# The only smaller characters are the log-scale exponents and math subscripts.
SCRIPTS = {'profiles': '−2−1−113', 'map': 'ddd', 'states': 'ccΣgggc', 'limits': 'ddddd'}


def glyphs(page):
    return [c for c in page.chars if c['text'].strip() and 'TimesNewRoman' in c['fontname']]


def size(char):
    return char['size'] if char['upright'] else char['width']


def check(filename):
    rows = placements()
    single = [i for i, (mode, _) in enumerate(rows) if mode == 'Column']
    assert single == [2, 3, 8, 9]
    with pdfplumber.open(filename) as doc:
        assert len(doc.pages) == 9
        for page, indices in zip(doc.pages, [(0,), (1,), (2, 3), (4,), (5,), (6,), (7,), (8, 9), (10,)]):
            assert not page.images and page.width == 612 and page.height == 792
            all_text = glyphs(page)
            for side, index in enumerate(indices):
                mode, name = rows[index]
                width = FULL if mode == 'Wide' else COLUMN
                left = (page.width - FULL) / 2 + side * (FULL - COLUMN)
                actual = [c for c in all_text if len(indices) == 1 or (c['x0'] > page.width/2) == bool(side)]
                with pdfplumber.open(ROOT / 'pics' / (name + '.pdf')) as plot:
                    source = glyphs(plot.pages[0])
                    scale = width / plot.pages[0].width
                assert source and len(actual) == len(source), name
                for a, b in zip(source, actual):
                    assert a['text'] == b['text'], name
                    assert abs(left + a['x0']*scale - b['x0']) < .08, (name, b['text'])
                    assert abs(size(a)*scale - size(b)) < .01, name
                    assert left <= b['x0'] <= b['x1'] <= left + width, name
                small = Counter(c['text'] for c in actual if size(c) < 8)
                assert small == Counter(SCRIPTS.get(Path(name).stem, '')), (name, small)
                print(f'{name:32s} {width*25.4/72:6.2f} mm  '
                      f'{min(size(c) for c in actual if size(c) >= 8):4.2f} pt')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    check(parser.parse_args().pdf)
