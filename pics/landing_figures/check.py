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
# These figures ship only as vector PDFs. All other illustrations need previews.
VECTOR_ONLY = {
    'thesis/landing_schematics': 3,
    'thesis/limits': 1, 'thesis/local': 1, 'thesis/phase': 1,
    'thesis/restart': 1, 'thesis/selection': 1, 'thesis/states': 1,
}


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


def check_thesis_inventory():
    """Check that every vector-only figure and its renderer match the thesis archive."""
    manifest = PICS.parent / 'paper/thesis/SHA256SUMS'
    hashes = {name: h for h, name in
              (line.split('  ', 1) for line in manifest.read_text().splitlines())}
    assets = [PICS / (key + '.pdf') for key in VECTOR_ONLY]
    assets.extend(PICS / 'thesis' / (name + '.py') for name in ('rail', 'heave', 'restart'))
    for path in assets:
        name = path.relative_to(PICS.parent).as_posix()
        assert sha256(path.read_bytes()).hexdigest() == hashes[name], name


def check(path):
    pages = PdfReader(path).pages
    key = path.relative_to(PICS).with_suffix('').as_posix()
    names = SHEET if key == 'x500_landing/landing_schematics' else (path.stem,)
    assert len(pages) == VECTOR_ONLY.get(key, len(names)), key
    previews = []
    for index, page in enumerate(pages):
        assert set(fonts(page['/Resources'])), key
        assert page.extract_text().strip(), key
        if key in VECTOR_ONLY:
            assert not page.images, key
            continue
        preview = path.with_name(names[index] + '.png')
        previews.append(preview)
        with Image.open(preview) as png:
            if key in PRINT:
                mm = float(page.mediabox.width) * 25.4 / 72
                assert abs(mm - 168) < .01, (key, mm)
                assert all(abs(d - 600) < .1 for d in png.info['dpi']), key
                for px, pt in zip(png.size, (page.mediabox.width, page.mediabox.height)):
                    assert abs(px - float(pt) * 600 / 72) < 1.01, key
                assert not page.images, key
                check_sources(path)
            png.verify()
    return len(pages), previews


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    files = sorted(PICS.rglob('*.pdf'))
    assert all((PICS / (name + '.pdf')).is_file() for name in PRINT)
    check_thesis_inventory()
    count, previews = 0, []
    for pdf in files:
        pages, images = check(pdf)
        count += pages
        previews.extend(images)
    found = set(PICS.rglob('*.png'))
    assert len(previews) == len(set(previews)), 'Duplicate preview assignment'
    assert found == set(previews), found.symmetric_difference(previews)
    print(f'{len(files)} PDFs, {count} pages, {len(previews)} matching PNGs and '
          f'{sum(VECTOR_ONLY.values())} vector-only pages. Times New Roman embedded.')
    print(f'{len(PRINT)} vector plates at 168 mm with 600 dpi previews and matching source hashes.')
