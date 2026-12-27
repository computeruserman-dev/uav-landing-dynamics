"""Check embedded fonts, previews and the artwork shipped with each manuscript."""
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from pypdf import PdfReader

PICS = Path(__file__).resolve().parents[1]
PRINT = {'rail_controls/reference', 'rail_controls/phase', 'rail_random/rail_random',
         'rail_selection/selection', 'rail_sensitivity/holdout',
         'n4/map/map', 'n4/states/states', 'touchdown_restart/touchdown_restart',
         'ship_landing/ship_landing', 'heave_limits/limits', 'mount_heave/mount_heave'}
SHEET = ('physical_model', 'free_bodies', 'rail_vehicle')
DEFAULT_FONTS = ('TimesNewRoman',)
ASSETS = {'.blend', '.pdf', '.png', '.py', '.tex', '.tikz'}


def fonts(resources, allowed=DEFAULT_FONTS):
    """Read Type 0 descendants and any fonts inside form objects."""
    # PDF dictionary indexing resolves indirect references, unlike dict.get().
    table = resources['/Font'] if '/Font' in resources else {}  # noqa: SIM401
    for font in table.values():
        font = font.get_object()
        for item in font.get('/DescendantFonts', [font]):
            face = item.get_object()
            name = str(face['/BaseFont']).split('+')[-1].lstrip('/')
            descriptor = face['/FontDescriptor']
            assert name.startswith(allowed), name
            files = ('/FontFile', '/FontFile2', '/FontFile3')
            assert any(descriptor[k].get_data() for k in files if k in descriptor), name
            yield name
    if '/XObject' in resources:
        for ref in resources['/XObject'].values():
            obj = ref.get_object()
            if obj['/Subtype'] == '/Form' and '/Resources' in obj:
                yield from fonts(obj['/Resources'], allowed)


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


def check_inventory(topic, archive, layer=None):
    """Match the topic's artwork and renderers to its paper or portable package."""
    paper = PICS.parent / 'paper' / topic
    hashes = {name: digest for digest, name in
              (line.split('  ', 1) for line in (paper / 'SHA256SUMS').read_text().splitlines())}
    folder = PICS / topic
    if layer:
        assert archive and layer['files'], topic
        folder /= layer['folder']
    prefix = folder.relative_to(PICS.parent).as_posix() + '/'
    if archive:
        bundle = paper / 'uav_landing_sources.zip'
        assert sha256(bundle.read_bytes()).hexdigest() == hashes[bundle.name], bundle
        with ZipFile(bundle) as z:
            if layer:
                # The IEEE package puts the assembly beside the typeset plates.
                hashes = {prefix + name: sha256(z.read(layer['archive_dir'] + '/' + name)).hexdigest()
                          for name in layer['files']}
            else:
                hashes = {name: sha256(z.read(name)).hexdigest()
                          for name in z.namelist() if name.startswith(prefix)}
    expected = {name for name in hashes if name.startswith(prefix) and Path(name).suffix in ASSETS}
    actual = {p.relative_to(PICS.parent).as_posix() for p in folder.rglob('*')
              if p.suffix in ASSETS and p.is_file()}
    assert expected and actual == expected, actual ^ expected
    for name in sorted(actual):
        assert sha256((PICS.parent / name).read_bytes()).hexdigest() == hashes[name], name


def deliveries():
    """Use explicit rules only for pages that have no one-to-one preview."""
    rules = {}
    for spec in sorted((PICS / 'landing_figures' / 'deliveries').glob('*.json')):
        config = json.loads(spec.read_text())
        check_inventory(spec.stem, config.get('archive', False), config.get('layer'))
        for stem, rule in config['figures'].items():
            key = spec.stem + '/' + stem
            assert (PICS / (key + '.pdf')).is_file(), key
            rules[key] = rule
    assert rules, 'Missing manuscript figure specifications'
    return rules


def check(path, rules):
    pages = PdfReader(path).pages
    key = path.relative_to(PICS).with_suffix('').as_posix()
    names = SHEET if key == 'x500_landing/landing_schematics' else (path.stem,)
    rule = rules.get(key)
    assert len(pages) == (rule['pages'] if rule else len(names)), key
    allowed = tuple(rule['fonts']) if rule and 'fonts' in rule else DEFAULT_FONTS
    previews, sources = [], []
    for index, page in enumerate(pages):
        embedded_fonts = set(fonts(page['/Resources'], allowed))
        if rule and rule.get('linework'):
            # Labels are added in LaTeX. Require actual painted paths in the source layer.
            assert not (embedded_fonts or page.extract_text().strip() or rule.get('panels')), key
            content = page.get_contents()
            paint = {b'S', b's', b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*'}
            assert content is not None and any(op in paint for _, op in content.operations), key
        else:
            assert embedded_fonts and page.extract_text().strip(), key
        if rule:
            # An illustrated plate can contain original panels, never preview copies.
            panels = rule.get('panels', [])
            assert len(page.images) == len(panels), key
            for embedded, name in zip(page.images, panels):
                source = path.with_name(name)
                with Image.open(source) as original:
                    assert embedded.image.mode == original.mode, source
                    assert embedded.image.size == original.size, source
                    assert embedded.image.tobytes() == original.tobytes(), source
                sources.append(source)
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
    return len(pages), previews, sources


def check_pngs(assigned):
    found = set(PICS.rglob('*.png'))
    assert len(assigned) == len(set(assigned)), 'Duplicate PNG assignment'
    assert found == set(assigned), found.symmetric_difference(assigned)


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    files = sorted(PICS.rglob('*.pdf'))
    assert all((PICS / (name + '.pdf')).is_file() for name in PRINT)
    rules = deliveries()
    count, previews, sources = 0, [], []
    for pdf in files:
        pages, images, panels = check(pdf, rules)
        count += pages
        previews.extend(images)
        sources.extend(panels)
    check_pngs(previews + sources)
    vector = sum(r['pages'] for r in rules.values() if not r.get('panels'))
    print(f'{len(files)} PDFs, {count} pages, {len(previews)} matching previews, '
          f'{len(sources)} source panels and {vector} vector-only pages. Fonts embedded.')
    print(f'{len(PRINT)} vector plates at 168 mm with 600 dpi previews and matching source hashes.')


if __name__ == '__main__':
    main()
