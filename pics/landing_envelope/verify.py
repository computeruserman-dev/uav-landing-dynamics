"""Verify a fresh or archived landing-envelope figure set without redrawing it."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pics/landing_figures"))
from check import fonts

PLATES = {"speed_decay", "contact_history", "shallow_valleys", "screening", "restart_energy",
          "atlas_stationary", "atlas_rail", "atlas_vessel"}
TABLES = {"cells", "shallow_counts", "screens", "grids", "landmarks", "restart", "energy"}


def digest_of(path):
    h = sha256()
    with path.open("rb") as f:
        for buffer in iter(lambda: f.read(1 << 20), b""):
            h.update(buffer)
    return h.hexdigest()


def check_sheet(path, width):
    with (path.with_suffix(".pdf")).open("rb") as stream:
        pages = PdfReader(stream).pages
        assert len(pages) == 1
        page = pages[0]
        names = set(fonts(page["/Resources"]))
        assert names and page.extract_text().strip() and not page.images, path
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        assert abs(w * 25.4 / 72 - width) < .01, (path, w)
        with Image.open(path.with_suffix(".png")) as image:
            assert all(abs(d-600) < .1 for d in image.info["dpi"]), path
            assert all(abs(n-p*600/72) <= 1.01 for n, p in zip(image.size, (w, h))), path
            image.verify()
    return names


def records(folder, name):
    with (folder / (name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def check_counts(folder):
    cells = records(folder, "cells")
    shallow = records(folder, "shallow_counts")
    screens = records(folder, "screens")
    grids = records(folder, "grids")
    assert (len(cells), len(shallow), len(screens), len(grids)) == (2880, 12, 12, 3)
    assert Counter(r["base"] for r in cells) == {"stationary": 960, "rail_pitch": 960, "vessel_pitch": 960}
    assert sum(int(r["planned"]) for r in cells) == 47040
    for cell in cells:
        n = int(cell["complete"])
        assert (n < int(cell["planned"])) == bool(cell["missing"])
        if not n:
            assert not any(cell[k] for k in ("minimum_G", "median_G", "phase_deg", "minimum_pair_id"))
            continue
        assert cell["minimum_pair_id"]
        if cell["base"] == "stationary":
            assert not cell["phase_deg"] and not cell["median_G"]
        else:
            assert float(cell["minimum_G"]) <= float(cell["median_G"])
            assert float(cell["phase_deg"]) in range(0, 360, 15)
    for grid in grids:
        b = grid["base"]
        done = sum(int(r["complete"]) for r in cells if r["base"] == b)
        assert done == int(grid["complete"]) == sum(int(grid[f"level_{i}"]) for i in range(1, 6))
        assert done + int(grid["unresolved"]) + int(grid["stops"]) == int(grid["planned"])
        for subset in (screens, shallow):
            assert all(int(r["complete"]) == done for r in subset if r["base"] == b)
    assert {r["label"] for r in records(folder, "landmarks")} == {"L01", "L03"}
    assert {r["label"] for r in records(folder, "restart")} == {f"L{i:02}" for i in range(1, 6)}
    assert len(records(folder, "energy")) == 2


def verify(folder, archive):
    expected = {f"{stem}.{ext}" for stem in PLATES for ext in ("pdf", "png")}
    expected.update({stem + ".csv" for stem in TABLES})
    meta = json.loads((folder / "figure.json").read_text())
    assert set(meta["outputs"]) == expected
    products = {p.name for p in folder.iterdir() if p.suffix in {".csv", ".pdf", ".png"}}
    assert products == expected
    assert meta["width_mm"] == 181.35 and meta["dpi"] == 600 and meta["font"] == "Times New Roman"
    for name, digest in meta["outputs"].items():
        assert digest_of(folder/name) == digest, name
    prefix = Path("data/landing_envelope")
    for name, digest in meta["sha256"].items():
        p = Path(name)
        assert p.parts[0] in ("config", "data", "pics") and ".." not in p.parts
        path = archive / p.relative_to(prefix) if prefix in p.parents else ROOT / p
        assert digest_of(path) == digest, path
    faces = set()
    for stem in sorted(PLATES):
        faces.update(check_sheet(folder/stem, meta["width_mm"]))
    check_counts(folder)
    print(f"{len(PLATES)} vector PDFs at {meta['width_mm']} mm, 600 dpi previews, "
          f"{len(TABLES)} source tables. Source and output hashes match.")
    print("Embedded fonts", *sorted(faces))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    parser.add_argument("--archive", type=Path, default=ROOT/"data/landing_envelope")
    args = parser.parse_args()
    verify(args.folder, args.archive)
