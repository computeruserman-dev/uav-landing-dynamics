"""Build or check the monochrome plates against the original three-page collection."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
from unicodedata import normalize

from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import ContentStream
import pypdfium2 as pdfium

HERE = Path(__file__).resolve().parent
ORIGINAL = '61f21eaf33aed0b17fa8fbf16be21041dcbd62709ff08533fa0363e11384a720'
# In the archive the force diagram precedes the rail suspension.
PLATES = ('landing_platform', 'force_balances', 'rail_suspension')
LABELS = {
    'landing_platform': ('Longitudinalview', 'Passivefeet', '2a=238.2mm', '2bf=241.6mm', 'h=228.6mm'),
    'force_balances': ('Aircraft/pitchplane', 'Aircraft/rollplane', 'Pad/pitchplane', 'Onemasslesssupport',
                       'N2+N3', 'N1+N4', 'N3+N4', 'N1+N2', '+θ', '+φ', 'mpg', 'MGθ', 'Fromairframe',
                       'Compressionδi', 'Rate', 'Frompad'),
    'rail_suspension': ('Urail,+x', 'u−−', 'u−+', 'u+−', 'u++', 'SecondaryK2,C2', 'PrimaryK1,C1'),
}
COLLECTION = 'landing_schematics.pdf'


def build(original, output):
    output.mkdir()
    shutil.copyfile(HERE / 'linework.tex', output / 'linework.tex')
    writer = PdfWriter()
    for index, frame in enumerate(PdfReader(original).pages):
        name = PLATES[index]
        shutil.copyfile(HERE / (name + '.tex'), output / (name + '.tex'))
        subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', name + '.tex'],
                       cwd=output, check=True, stdout=subprocess.DEVNULL)
        log = (output / (name + '.log')).read_text(errors='replace')
        assert not any(s in log for s in ('Warning:', 'Overfull', 'Missing character:')), name
        plate, = PdfReader(output / (name + '.pdf')).pages
        # Keep the float height and aspect ratio of the artwork, without stretching it.
        scale = float(frame.mediabox.width) / float(plate.mediabox.width)
        gap = (float(frame.mediabox.height) - scale * float(plate.mediabox.height)) / 2
        assert 0 <= gap < 3, (name, gap)
        plate.add_transformation(Transformation().scale(scale).translate(ty=gap))
        plate.mediabox = frame.mediabox
        writer.add_page(plate).compress_content_streams()
    writer.write(output / COLLECTION)
    return output / COLLECTION


def check(original, target):
    old, new = PdfReader(original), PdfReader(target)
    assert len(new.pages) == len(old.pages) == 3
    for i, page in enumerate(new.pages):
        assert page.mediabox == old.pages[i].mediabox
        ops = {op for _, op in ContentStream(page.get_contents(), new).operations}
        assert {b'G', b'g'} <= ops
        assert not ops.intersection(b'rg RG k K cs CS sc SC scn SCN sh Do BI'.split())
        for font in page['/Resources']['/Font'].values():
            obj = font.get_object()
            assert obj['/Subtype'] != '/Type3'
            assert any(key in obj['/FontDescriptor'] for key in ('/FontFile', '/FontFile2', '/FontFile3'))
        text = ''.join(normalize('NFKC', page.extract_text()).split())
        assert all(label in text for label in LABELS[PLATES[i]]), text
        if PLATES[i] == 'force_balances':
            # The pitch-plane and pad diagrams share the same two pairs of feet.
            for term in ('N2+N3', 'N1+N4', 'Ni'):
                assert text.count(term) == 2, term
    with pdfium.PdfDocument(str(target)) as doc:
        for page in doc:
            bitmap = page.render(scale=3)
            pixels = bitmap.to_numpy()
            assert (pixels[:, :, 0] == pixels[:, :, 1]).all()
            assert (pixels[:, :, 1] == pixels[:, :, 2]).all()
            bitmap.close()
            page.close()
    print('Verified three grayscale plates, embedded fonts, load labels and original page sizes.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path, help='Original three-page PDF from H076')
    parser.add_argument('--out', type=Path, help='New directory for an optional fresh build')
    args = parser.parse_args()
    assert sha256(args.original.read_bytes()).hexdigest() == ORIGINAL
    path = build(args.original, args.out) if args.out else HERE / COLLECTION
    check(args.original, path)
