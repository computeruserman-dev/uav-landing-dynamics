"""Check the provenance, labels, font embedding and print margins of the two plates."""
from pathlib import Path
from hashlib import sha256
import json
import sys

from PIL import Image, ImageOps
from pypdf import PdfReader
import pypdfium2 as pdfium

if not __debug__:
    raise RuntimeError('Run with assertions enabled.')
here = Path(__file__).resolve().parent
folder = Path(sys.argv[1]) if len(sys.argv) > 1 else here
meta = json.loads((folder / 'figure.json').read_text())
for group, root in [('inputs', here.parents[1]), ('outputs', folder)]:
    for path, expected in meta[group].items():
        assert sha256((root / path).read_bytes()).hexdigest() == expected, path
for name, labels in [('reference', ['All four feet clear', '17.37 mm', '1.66 mm']),
                     ('mount_selection', ['All feet clear', '45.85 ms', '71.73 ms', '38.20 N',
                                          '38.64 N', '52.65 N', '53.40 N', '39.61 N', '14.70 N'])]:
    path = folder / (name + '.pdf')
    page, = PdfReader(path).pages
    text = page.extract_text()
    assert all(label in text for label in labels) and 'First flight' not in text
    for font in page['/Resources']['/Font'].values():
        font = font.get_object()
        if '/DescendantFonts' in font:
            font = font['/DescendantFonts'][0].get_object()
        assert '/FontFile2' in font['/FontDescriptor'] and font['/Subtype'] != '/Type3'
    with Image.open(path.with_suffix('.png')) as preview:
        assert abs(preview.info['dpi'][0]-600) < 1
        preview.verify()
    with pdfium.PdfDocument(str(path)) as doc:
        bitmap = doc[0].render(scale=2.5)
        im = bitmap.to_pil().convert('RGB')
        for mode in ['RGB', 'L']:
            mask = ImageOps.invert(im.convert(mode))
            x, y, u, v = mask.getbbox()
            assert min(x, y, im.width-u, im.height-v) >= 2
        bitmap.close()
    print(name, 'checked inputs, labels, embedded type, 600 dpi export and color and grayscale margins')
