"""Check embedded fonts for the research figures and the six print exports."""
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

PICS = Path(__file__).resolve().parents[1]
PRINT = {'n4/map/map', 'n4/states/states', 'touchdown_restart/touchdown_restart',
         'ship_landing/ship_landing', 'heave_limits/limits', 'mount_heave/mount_heave'}
SHEET = ('physical_model', 'free_bodies', 'rail_vehicle')


def fonts(resources):
    """Read Type 0 descendants and any fonts inside form objects."""
    table = resources['/Font'] if '/Font' in resources else {}
    for font in table.values():
        font = font.get_object()
        for item in font.get('/DescendantFonts', [font]):
            face = item.get_object()
            name = str(face['/BaseFont']).split('+')[-1].lstrip('/')
            descriptor = face['/FontDescriptor']
            assert name.startswith('TimesNewRoman'), name
            assert any(k in descriptor for k in ('/FontFile2', '/FontFile3')), name
            yield name
    if '/XObject' in resources:
        for ref in resources['/XObject'].values():
            obj = ref.get_object()
            if obj['/Subtype'] == '/Form' and '/Resources' in obj:
                yield from fonts(obj['/Resources'])


def check(path):
    pages = PdfReader(path).pages
    key = path.relative_to(PICS).with_suffix('').as_posix()
    names = SHEET if key == 'x500_landing/landing_schematics' else (path.stem,)
    assert len(pages) == len(names), key
    for page, name in zip(pages, names):
        assert set(fonts(page['/Resources'])), key
        assert page.extract_text().strip(), key
        with Image.open(path.with_name(name + '.png')) as png:
            if key in PRINT:
                mm = float(page.mediabox.width) * 25.4 / 72
                assert abs(mm - 168) < .01, (key, mm)
                assert all(abs(d - 600) < .1 for d in png.info['dpi']), key
                for px, pt in zip(png.size, (page.mediabox.width, page.mediabox.height)):
                    assert abs(px - float(pt) * 600 / 72) < 1.01, key
                assert not page.images, key
                meta = json.loads(path.with_name('figure.json').read_text())
                assert meta['dpi'] == 600 and meta['font'] == 'Times New Roman', key
                for source, digest in meta['sha256'].items():
                    assert sha256((PICS.parent / source).read_bytes()).hexdigest() == digest, source
            png.verify()
    return len(pages)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    files = sorted(PICS.rglob('*.pdf'))
    assert all((PICS / (name + '.pdf')).is_file() for name in PRINT)
    count = sum(check(p) for p in files)
    assert count == len(list(PICS.rglob('*.png')))
    print(f'{len(files)} PDFs, {count} pages and matching PNGs. Times New Roman embedded.')
    print(f'{len(PRINT)} vector plates at 168 mm with 600 dpi previews and matching source hashes.')
