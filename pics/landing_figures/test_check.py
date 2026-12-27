"""Reject missing, stale or misclassified figure assets without editing the originals."""
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

if __package__:
    from . import check
else:
    import check


class InventoryTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        pics = root / 'pics'
        change = patch.object(check, 'PICS', pics)
        change.start()
        self.addCleanup(change.stop)
        self.asset = pics / 'example' / 'plot.pdf'
        self.asset.parent.mkdir(parents=True)
        self.asset.write_bytes(b'original')
        self.paper = root / 'paper' / 'example'
        self.paper.mkdir(parents=True)
        self.manifest = self.paper / 'SHA256SUMS'
        self.name = 'pics/example/plot.pdf'
        self.manifest.write_text(f'{sha256(self.asset.read_bytes()).hexdigest()}  {self.name}\n')

    def test_stale_or_missing_asset(self):
        check.check_inventory('example', False)
        self.asset.write_bytes(b'replacement')
        with self.assertRaises(AssertionError):
            check.check_inventory('example', False)
        self.asset.unlink()
        with self.assertRaises(AssertionError):
            check.check_inventory('example', False)

    def test_unlisted_renderer(self):
        self.asset.with_suffix('.py').touch()
        with self.assertRaises(AssertionError):
            check.check_inventory('example', False)

    def test_bundle_and_contents(self):
        bundle = self.paper / 'uav_landing_sources.zip'
        with ZipFile(bundle, 'w') as z:
            z.write(self.asset, self.name)
        self.manifest.write_text(f'{sha256(bundle.read_bytes()).hexdigest()}  {bundle.name}\n')
        check.check_inventory('example', True)
        self.asset.write_bytes(b'changed')
        with self.assertRaises(AssertionError):
            check.check_inventory('example', True)
        self.asset.write_bytes(b'original')
        with ZipFile(bundle, 'a') as z:
            z.writestr('extra.txt', 'changed bundle')
        with self.assertRaises(AssertionError):
            check.check_inventory('example', True)

    def test_missing_stray_and_duplicate_png(self):
        png = self.asset.with_suffix('.png')
        with self.assertRaises(AssertionError):
            check.check_pngs([png])
        png.touch()
        check.check_pngs([png])
        with self.assertRaises(AssertionError):
            check.check_pngs([])
        with self.assertRaises(AssertionError):
            check.check_pngs([png, png])

    def test_packaged_layer(self):
        layer = {'folder': 'fig2', 'archive_dir': 'plates', 'files': ['scene.blend']}
        scene = self.asset.parent / 'fig2/scene.blend'
        scene.parent.mkdir()
        scene.write_bytes(b'original')
        bundle = self.paper / 'uav_landing_sources.zip'
        with ZipFile(bundle, 'w') as z:
            z.write(scene, 'plates/scene.blend')
        self.manifest.write_text(f'{sha256(bundle.read_bytes()).hexdigest()}  {bundle.name}\n')
        check.check_inventory('example', True, layer)
        scene.write_bytes(b'replaced')
        with self.assertRaises(AssertionError):
            check.check_inventory('example', True, layer)
        scene.unlink()
        with self.assertRaises(AssertionError):
            check.check_inventory('example', True, layer)


class PageTests(unittest.TestCase):
    def test_linework_requires_an_explicit_rule_and_painted_paths(self):
        from pypdf import PdfWriter

        key = 'ijass_ieee/fig2/landing_assembly'
        path = check.PICS / (key + '.pdf')
        with self.assertRaises(AssertionError):
            check.check(path, {key: {'pages': 1}})
        rule = {'pages': 1, 'linework': True}
        self.assertEqual(check.check(path, {key: rule}), (1, [], []))
        key = 'rail_controls/reference'
        with self.assertRaises(AssertionError):
            check.check(check.PICS / (key + '.pdf'), {key: rule})
        with TemporaryDirectory() as tmp, patch.object(check, 'PICS', Path(tmp)):
            blank = check.PICS / 'blank.pdf'
            writer = PdfWriter()
            writer.add_blank_page(width=540, height=480)
            writer.write(blank)
            with self.assertRaises(AssertionError):
                check.check(blank, {'blank': rule})

    def test_original_font_call(self):
        # The envelope study imports fonts directly for its single-page plates.
        page = check.PdfReader(check.PICS / 'rail_controls/reference.pdf').pages[0]
        names = set(check.fonts(page['/Resources']))
        self.assertTrue(names and all(name.startswith('TimesNewRoman') for name in names))

    def test_sheet_count_and_fonts(self):
        key = 'x500_landing/landing_schematics'
        path = check.PICS / (key + '.pdf')
        self.assertEqual(check.check(path, {key: {'pages': 3}}), (3, [], []))
        with self.assertRaises(AssertionError):
            check.check(path, {key: {'pages': 1}})
        with self.assertRaises(AssertionError):
            check.check(path, {key: {'pages': 3, 'fonts': ['WrongFamily']}})

    def test_declared_plates(self):
        for key, rule in check.deliveries().items():
            path = check.PICS / (key + '.pdf')
            panels = rule.get('panels', [])
            expected = (rule['pages'], [], [path.with_name(n) for n in panels])
            self.assertEqual(check.check(path, {key: rule}), expected)
            wrong_sets = [[]] if panels else [['unexpected.png']]
            if len(panels) > 1:
                wrong_sets.append(panels[::-1])
            for wrong in wrong_sets:
                with self.subTest(key=key, panels=wrong), self.assertRaises(AssertionError):
                    check.check(path, {key: dict(rule, panels=wrong)})


if __name__ == '__main__':
    unittest.main()
