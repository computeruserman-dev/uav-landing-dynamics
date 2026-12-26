"""Check the speed-range and rail panels without importing the plotting code."""

from argparse import ArgumentParser
import csv
import json
from math import hypot
from pathlib import Path
import sys

from PIL import ImageOps
from pypdf import PdfReader
import pypdfium2 as pdfium

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pics"))
from landing_envelope.verify import check_sheet, digest_of

DIMENSIONS = {"mount_selection": [181.35, 112], "speed_range": [88.57, 52]}


def read(name):
    with (ROOT / "data" / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def check_document(folder, name):
    path = folder / name
    width, height = DIMENSIONS[name]
    check_sheet(path, width)
    page = PdfReader(path.with_suffix(".pdf")).pages[0]
    assert abs(float(page.mediabox.height) * 25.4 / 72 - height) < .01
    sizes = []

    def inspect(text, cm, tm, font, size):
        if text.strip() and text.strip() != "Σ":  # Mathematical subscript in F_Σ
            sizes.append(size * hypot(*cm[:2]) * hypot(*tm[:2]))

    text = page.extract_text(visitor_text=inspect)
    assert min(sizes) >= 8, (name, min(sizes))
    with pdfium.PdfDocument(path.with_suffix(".pdf")) as doc:
        frame = doc[0]
        for gray in (False, True):
            bitmap = frame.render(scale=180 / 72, grayscale=gray)
            ink = ImageOps.invert(bitmap.to_pil().convert("L"))
            left, top, right, bottom = ink.getbbox()
            assert min(left, top, ink.width - right, ink.height - bottom) >= 3
            bitmap.close()
        frame.close()
    print(f"{name} at {width} × {height} mm, smallest ordinary text {min(sizes):g} pt")
    return " ".join(text.split())


def check_labels(selection, limits):
    replays = read("mount_selection_loss/rail_case_replay_check.csv")
    traces = {r["mount"]: r for r in replays if float(r["phase"]) == 0 and r["side"] == "p"}
    all_phases = read("mount_selection_loss/rail_case_phase.csv")
    for mount, row in traces.items():
        for key in ("Q", "P"):
            assert f"{float(row[key]):.2f} N" in selection
        for key in ("release_s", "return_s"):
            if row[key]:
                assert f"{1000 * float(row[key]):.2f} ms" in selection
        peak = max((r for r in all_phases if r["mount"] == mount), key=lambda r: float(r["p_P"]))
        assert f"{mount} {float(peak['p_P']):.2f} N at {peak['phase']}°" in selection
    groups = [r for r in read("mount_selection_loss/fixed_phase_selection.csv") if
              r["status"] == "complete" and r["rule"] == "eligible" and r["base"] != "stationary"]
    largest = max(groups, key=lambda r: float(r["loss_N"]))
    carrier = {"rail_pitch": "Rail", "vessel_pitch": "Vessel"}[largest["base"]]
    assert f"{carrier}, {float(largest['ms']):g} ms, {float(largest['loss_N']):.2f} N" in selection
    assert f"{len(groups)} scenarios" in selection
    assert "Eligible over the current range" in limits and "Eligible over all ten speeds" in limits
    summary = read("speed_range_selection/prefix_summary.csv")
    count, = {int(r["n"]) for r in summary}
    assert f"Different choices (of {count})" in limits
    positive_counts = [r[field] for field in ("current_changed", "fixed_changed")
                       for r in summary if int(r[field]) > 0]
    assert " ".join(positive_counts) in limits


def verify(folder):
    meta = json.loads((folder / "figure.json").read_text())
    assert meta["size_mm"] == DIMENSIONS
    assert meta["dpi"] == 600 and meta["font"] == "Times New Roman"
    expected = {f"{stem}.{ext}" for stem in DIMENSIONS for ext in ("pdf", "png")}
    assert set(meta["outputs"]) == expected
    assert {p.name for p in folder.iterdir() if p.suffix in (".pdf", ".png")} == expected
    assert {"pics/speed_range_selection/plot.py", "data/speed_range_selection/range_prefix.csv",
            "data/speed_range_selection/prefix_summary.csv"} <= meta["inputs"].keys()
    for group, base in [("inputs", ROOT), ("outputs", folder)]:
        for name, digest in meta[group].items():
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            assert digest_of(base / name) == digest, (group, name)
    check_labels(check_document(folder, "mount_selection"), check_document(folder, "speed_range"))
    print("Checked source and output hashes, labels, embedded fonts, 600 dpi previews, "
          "and 180 dpi color and grayscale page margins.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    verify(parser.parse_args().folder)
