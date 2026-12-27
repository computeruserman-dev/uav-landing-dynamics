"""Check the two IEEE review PDFs in a delivery or TeX build directory."""
import argparse
import re
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit

import pypdfium2 as pdfium
from pypdfium2 import raw
from pypdf import PdfReader
from pypdf.generic import Destination, IndirectObject
from PIL import Image, ImageChops

ART = Path(__file__).resolve().parents[2] / "pics/landing_design"


def check_fonts(resources, seen, fonts):
    if not resources:
        return
    if "/Font" in resources:
        for ref in resources["/Font"].values():
            obj = ref.get_object()
            descendants = obj["/DescendantFonts"] if "/DescendantFonts" in obj else [obj]
            for face in descendants:
                face = face.get_object()
                name = str(face.get("/BaseFont", face.get("/Name", "Type3")))
                if face["/Subtype"] == "/Type3":
                    assert face["/CharProcs"], ("empty Type 3 font", name)
                else:
                    assert "/FontDescriptor" in face, ("unembedded font", name)
                    fd = face["/FontDescriptor"]
                    assert any(fd[k].get_data() for k in ("/FontFile", "/FontFile2", "/FontFile3")
                               if k in fd), ("missing font program", name)
                fonts.add(name)
    if "/XObject" in resources:
        for ref in resources["/XObject"].values():
            obj = ref.get_object()
            if obj.get("/Subtype") == "/Form" and id(obj) not in seen:
                seen.add(id(obj))
                if "/Resources" in obj:
                    check_fonts(obj["/Resources"], seen, fonts)


def outline_items(items):
    for item in items:
        if isinstance(item, list):
            yield from outline_items(item)
        else:
            yield item


def properties(pdf):
    named = pdf.named_destinations
    npages = len(pdf.pages)
    stats = Counter()
    fonts, seen = set(), set()

    def dest_page(destination):
        if isinstance(destination, IndirectObject):
            destination = destination.get_object()
        if isinstance(destination, Destination):
            return pdf.get_destination_page_number(destination)
        if isinstance(destination, str):
            key = str(destination).lstrip("/")
            assert key in named, ("undefined link target", key)
            return pdf.get_destination_page_number(named[key])
        if isinstance(destination, list) and destination:
            ref = destination[0]
            for i, page in enumerate(pdf.pages):
                if ref == page.indirect_reference or ref is page:
                    return i
        raise ValueError(f"Unresolved destination {destination!r}")

    for key, dest in named.items():
        assert 0 <= dest_page(dest) < npages, ("invalid named destination", key)
    for item in outline_items(pdf.outline):
        assert 0 <= dest_page(item) < npages, ("invalid bookmark", item.title)
        stats["bookmarks"] += 1
    for i, page in enumerate(pdf.pages, 1):
        sizes = [(float(box.width), float(box.height)) for box in (page.mediabox, page.cropbox)]
        assert all(abs(w - 612) < .1 and abs(h - 792) < .1 for w, h in sizes), (i, sizes)
        assert not page.rotation and float(page.user_unit) == 1, ("page transform", i)
        check_fonts(page["/Resources"], seen, fonts)
        for ref in (page["/Annots"] if "/Annots" in page else []):
            link = ref.get_object()
            if link["/Subtype"] != "/Link":
                continue
            x, y, right, top = map(float, link["/Rect"])
            assert -.5 <= x < right <= 612.5 and -.5 <= y < top <= 792.5, (i, link["/Rect"])
            if "/Dest" in link:
                dst = link["/Dest"]
            else:
                action = link["/A"]
                if action["/S"] == "/URI":
                    uri = urlsplit(action["/URI"])
                    assert uri.scheme in ("https", "http") and uri.netloc, (i, uri)
                    stats["urls"] += 1
                    continue
                assert action["/S"] == "/GoTo", (i, action)
                dst = action["/D"]
            assert 0 <= dest_page(dst) < npages, (i, dst)
            stats["internal links"] += 1
    assert stats["internal links"] and stats["bookmarks"] and fonts, (stats, fonts)
    stats["embedded fonts"] = len(fonts)
    stats["destinations"] = len(named)
    stats["pages"] = npages
    return named, stats


def check_counts(named, counts):
    # Hyperref anchors do not depend on Roman numbering or two-column text order.
    for prefix, count in zip(("figure", "table", "equation"), counts):
        keys = [key for key in named if key.startswith(prefix + ".")]
        assert len(keys) == count, (prefix, "expected", count, "found", keys)
        if all(re.fullmatch(prefix + r"\.S?[0-9]+", key) for key in keys):
            assert sorted(int(re.search(r"\d+$", key)[0]) for key in keys) == list(range(1, count + 1)), keys


def art_check(pdf, named, path, supplement):
    figs = [k for k in named if k.startswith("figure.")]
    figs.sort(key=lambda k: (pdf.get_destination_page_number(named[k]), -float(named[k].top or 0)))
    with pdfium.PdfDocument(path) as doc:
        assert len(doc) == len(pdf.pages)
        for number, name in enumerate(figs[:2], 1):
            label = f'Fig. {"S" if supplement else ""}{number}'
            dest = named[name]
            idx = pdf.get_destination_page_number(dest)
            page = doc[idx]
            try:
                forms = [obj.get_bounds() for obj in page.get_objects(
                    filter=[raw.FPDF_PAGEOBJ_FORM], max_depth=1)]
                forms = [rect for rect in forms if rect[2]-rect[0] > 90 and rect[3]-rect[1] > 40]
                assert forms, (label, idx + 1, "no included PDF form")
                # IEEEtran anchors each caption at its baseline, below the illustration.
                if len(forms) == 1:
                    bounds = forms[0]
                else:
                    bounds = min(forms, key=lambda rect: abs(rect[1] - float(dest.top)))
                left, bottom, right, top = bounds
                assert -1 <= left < right <= 613 and -1 <= bottom < top <= 793, (label, bounds)
                if not supplement and number == 1:
                    intro = next(i for i in outline_items(pdf.outline) if "introduction" in i.title.lower())
                    first = pdf.get_destination_page_number(intro)
                    last = pdf.get_destination_page_number(named["section.2"]) if "section.2" in named else first + 1
                    assert first == idx == 0 and last > idx, (label, "outside Introduction", idx + 1, first + 1, last + 1)
                    images = [img.image for img in pdf.pages[idx].images]
                    assert len(images) == 2, (label, "expected only two source images", len(images))
                    for stem, embedded in zip(("train", "ship"), images):
                        src = ART / (stem + "_approach.png")
                        with Image.open(src) as im:
                            assert im.mode == embedded.mode and im.size == embedded.size, src
                            assert im.tobytes() == embedded.tobytes(), (label, "changed source pixels", src)
                    print(label, "page", idx + 1, "Introduction, both PNGs matched pixel for pixel")
                else:
                    crop = (max(0, left), max(0, bottom), max(0, 612-right), max(0, 792-top))
                    bm = page.render(scale=2.5, crop=crop)
                    try:
                        r, g, b = bm.to_pil().convert("RGB").split()
                        spread = max(ImageChops.difference(a, c).getextrema()[1] for a, c in ((r,g),(g,b),(r,b)))
                        assert spread <= 1 and r.getextrema()[0] < 100, (label, "colour or blank", spread)
                        print(label, "page", idx + 1, "monochrome at 180 dpi, max channel spread", spread)
                    finally:
                        bm.close()
            finally:
                page.close()


def verify(path, supplement):
    reader = PdfReader(path)
    named, stats = properties(reader)
    counts = (3, 15, 10) if supplement else (6, 2, 10)
    check_counts(named, counts)
    print(path.name, dict(stats), "figures, tables, equations", counts)
    art_check(reader, named, path, supplement)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    verify(args.folder / "uav_landing.pdf", False)
    verify(args.folder / "technical_supplement.pdf", True)
