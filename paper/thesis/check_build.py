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


def inspect(folder, master):
    stem = Path(folder) / master
    main = master == "uav_landing"
    pages, figures, tables, equations, sections = (15, 10, 5, 17, 1) if main else (6, 3, 3, 0, 5)
    log = stem.with_suffix(".log").read_text(errors="replace")
    assert not re.search(r"(Warning:|Overfull|Underfull|Missing character:|^!)", log, re.M)
    aux = stem.with_suffix(".aux").read_text()
    for kind, count in (("fig", figures), ("tab", tables), ("eq", equations), ("app", sections)):
        assert len(re.findall(r"\\newlabel\{"+kind+":", aux)) == count, kind
    expected = {
        "fig:geometry": "1", "fig:vehicle": "2", "fig:forces": "3",
        "fig:railpulse": "4", "fig:railphase": "5", "fig:railspace": "6",
        "fig:railholdout": "7", "fig:local": "8", "fig:states": "9",
        "fig:limits": "10", "tab:inputs": "I", "tab:railreference": "II",
        "tab:railspeed": "III", "tab:railspace": "IV", "tab:thrustchoice": "V",
        "eq:phasemap": "10", "eq:compression": "11", "eq:guiderate": "12",
        "eq:dynpower": "17",
    } if main else {
        "fig:capacity": "1", "fig:reaction": "2", "fig:reversal": "3",
        "tab:orders": "I", "tab:margins": "II", "tab:crossed": "III",
    }
    for key, number in expected.items():
        assert r"\newlabel{"+key+"}{{"+number+"}" in aux, key
    refs = [k for group in re.findall(r"\\citation\{(.*?)\}", aux) for k in group.split(",")]
    ordered = list(dict.fromkeys(refs))
    if main:
        assert len(ordered) == 12 and ordered[7] == "Archive"
    else:
        assert ordered == ["Archive"]
    assert ordered == re.findall(r"\\bibcite\{(.*?)\}", aux)
    path = stem.with_suffix(".pdf")
    pdf = PdfReader(path)
    assert len(pdf.pages) == pages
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
    if main:
        assert "https://doi.org/10.1115/1.3423596" in urls
        assert any("5dbee5979" in url for url in urls)
    joined = "\n".join(text)
    assert not re.search(r"\bC(10|25|50)\b|\?\?|EVIDENCE_SHA|when the guide could only push", joined)
    if main:
        assert all(s in joined for s in ("C25D10", "C25D25", "C25D50", "745", "666", "692", "646"))
    else:
        assert "Table V" in joined and "Table VI" not in joined
    assert [int(x) for x in re.findall(r"Fig\. (\d+)\.", joined)] == list(range(1, figures + 1))
    print(len(pdf.pages), "pages,", len(dests), "targets,", len(links), "links,", len(urls), "unique URLs")
    return text, links


def render(folder, master):
    with pdfium.PdfDocument(str(folder / (master + ".pdf"))) as doc:
        for page in doc:
            bitmap = page.render(scale=2.5)
            yield sha256(bitmap.to_numpy().tobytes()).hexdigest()
            bitmap.close()
            page.close()


left, right, bundle = map(Path, sys.argv[1:])
files = sources()
with ZipFile(bundle) as z:
    assert z.namelist() == sorted(files) and all(z.read(k) == v for k, v in files.items())
for master in ("uav_landing", "technical_supplement"):
    assert inspect(left, master) == inspect(right, master)
    a, b = list(render(left, master)), list(render(right, master))
    assert a == b, [i for i, (x, y) in enumerate(zip(a, b), 1) if x != y]
print("Both documents agree in source inventory, numbering, text, links and 180 dpi renders.")
