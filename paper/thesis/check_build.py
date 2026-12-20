"""Check two clean builds, their links, numbering and rendered pages."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from pypdf import PdfReader
import pypdfium2 as pdfium

from package import sources

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")


def inspect(folder):
    stem = Path(folder) / "uav_landing"
    log = stem.with_suffix(".log").read_text(errors="replace")
    assert not re.search(r"(Warning:|Overfull|Underfull|Missing character:|^!)", log, re.M)
    aux = stem.with_suffix(".aux").read_text()
    for kind, count in (("fig", 17), ("tab", 13), ("eq", 19), ("app", 4)):
        assert len(re.findall(r"\\newlabel\{"+kind+":", aux)) == count
    for key, expected in (("fig:railholdout", "8"), ("fig:local", "11"), ("fig:restart", "12"),
                          ("fig:limits", "14"), ("tab:thrustchoice", "VI"), ("tab:orders", "XI"),
                          ("eq:rank", "17"), ("eq:guiderate", "19")):
        assert r"\newlabel{"+key+"}{{"+expected+"}" in aux
    refs = [k for group in re.findall(r"\\citation\{(.*?)\}", aux) for k in group.split(",")]
    ordered = list(dict.fromkeys(refs))
    assert len(ordered) == 12 and ordered[7] == "Archive"
    assert ordered == re.findall(r"\\bibcite\{(.*?)\}", aux)
    path = stem.with_suffix(".pdf")
    pdf = PdfReader(path)
    assert len(pdf.pages) == 27
    dests = pdf.named_destinations
    assert all(0 <= pdf.get_destination_page_number(d) < len(pdf.pages) for d in dests.values())
    text, links = [], []
    for page in pdf.pages:
        assert list(page.mediabox) == [0, 0, 612, 792]
        text.append(page.extract_text())
        for link in page.get("/Annots", []):
            annotation = link.get_object()
            action = annotation["/A"]
            if action["/S"] == "/GoTo":
                assert action["/D"] in dests
                links.append(("goto", action["/D"]))
            else:
                assert action["/S"] == "/URI" and action["/URI"].startswith("https://")
                links.append(("url", action["/URI"]))
            left, bottom, right, top = annotation["/Rect"]
            assert 0 <= left < right <= 612 and 0 <= bottom < top <= 792
    urls = {link for kind, link in links if kind == "url"}
    assert any(url.endswith("/data/screen_audit/table_vi.zip") for url in urls)
    assert any("8f57180c55" in url and url.endswith("evidence.md") for url in urls)
    assert "https://doi.org/10.1115/1.3423596" in urls
    joined = "\n".join(text)
    assert not re.search(r"\bC(10|25|50)\b|\?\?|EVIDENCE_SHA|when the guide could only push", joined)
    assert all(s in joined for s in ("C25D10", "C25D25", "C25D50", "745", "666", "692", "646"))
    assert [int(x) for x in re.findall(r"Fig\. (\d+)\.", joined)] == list(range(1, 18))
    print(len(pdf.pages), "pages,", len(dests), "targets,", len(links), "links,", len(urls), "unique URLs")
    return text, links


def render(folder):
    with pdfium.PdfDocument(str(folder / "uav_landing.pdf")) as doc:
        for page in doc:
            bitmap = page.render(scale=2.5)
            yield sha256(bitmap.to_numpy().tobytes()).hexdigest()
            bitmap.close()
            page.close()


left, right, bundle = map(Path, sys.argv[1:])
files = sources()
with ZipFile(bundle) as z:
    assert z.namelist() == sorted(files) and all(z.read(k) == v for k, v in files.items())
assert inspect(left) == inspect(right)
a, b = list(render(left)), list(render(right))
assert a == b, [i for i, (x, y) in enumerate(zip(a, b), 1) if x != y]
print("Source inventory, numbering, text, link actions and all 180 dpi page renders agree.")
