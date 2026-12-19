"""Check embedded fonts in every illustration and verify all thesis plates."""
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

PICS = Path(__file__).resolve().parents[1]
PRINT = {'rail_controls/reference', 'rail_controls/phase', 'rail_random/rail_random',
         'rail_selection/selection', 'rail_sensitivity/holdout',
         'n4/map/map', 'n4/states/states', 'touchdown_restart/touchdown_restart',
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


def check_sources(path):
    """Use the existing study inventories, including the holdout checksum list."""
    study = path.parent.name
    if study == 'rail_sensitivity':
        inventory = PICS.parent / 'docs/research/rail_sensitivity/SHA256SUMS'
        hashes = {name: h for h, name in
                  (line.split('  ', 1) for line in inventory.read_text().splitlines())}
        required = ['data/rail_sensitivity/pairs.csv.gz', 'data/rail_sensitivity/stats/summary.csv',
                    'pics/rail_sensitivity/holdout.pdf', 'pics/rail_sensitivity/holdout.png',
                    'pics/rail_sensitivity/plot.py', 'pics/landing_figures/style.py',
                    'pics/landing_figures/plates.py']
        sources = {name: hashes[name] for name in required}
    else:
        manifest = 'inputs.json' if study == 'rail_controls' else 'figure.json'
        meta = json.loads(path.with_name(manifest).read_text())
        assert meta['dpi'] == 600 and meta['font'] == 'Times New Roman', path
        sources = meta['sources'] if study == 'rail_selection' else meta['sha256']
        for name, digest in meta.get('outputs', {}).items():
            assert sha256(path.with_name(name).read_bytes()).hexdigest() == digest, name
    assert path.with_name('plot.py').relative_to(PICS.parent).as_posix() in sources
    assert 'pics/landing_figures/style.py' in sources
    if study != 'mount_heave':
        assert 'pics/landing_figures/plates.py' in sources
    for source, digest in sources.items():
        assert sha256((PICS.parent / source).read_bytes()).hexdigest() == digest, source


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
                check_sources(path)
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
