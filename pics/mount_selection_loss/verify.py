"""Check the H078 figure package directly from its outputs and source hashes."""
import argparse
from collections import Counter
import json
from math import isclose
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/"pics"))
from landing_envelope.verify import check_sheet, digest_of, records

SHEETS = {"speed_decay", "contact_history", "mechanism", "mount_selection", "transitions", "segmentation"}
CSV_ROWS = dict(load_cells=240, crossing=1, restarts=2, heave=61, rail=48, speeds=10,
                fixed=159, matrix=12, sensitivity=12)


def check_data(tables):
    cells = tables["load_cells"]
    assert {r["mount"] for r in cells} == {"C25D10"}
    assert sum(int(r["complete"]) for r in cells) == 3920
    for r in cells:
        assert int(r["reversals"]) <= int(r["amplifications"]) <= int(r["complete"]) == int(r["planned"])
    bracket, = tables["crossing"]
    assert float(bracket["force_lo_N"]) <= float(bracket["rigid_peak_N"]) < float(bracket["force_hi_N"])
    assert (float(bracket["lo_ms"]), float(bracket["hi_ms"])) == (153.375, 153.5)
    assert {r["label"] for r in tables["restarts"]} == {"L03", "B03"}
    for r in tables["restarts"]:
        change = float(r["release_N"])+float(r["approach_N"])
        assert isclose(change, float(r["delta_N"]))
        assert isclose(100*change/float(r["rigid_N"]), float(r["increase_pct"]))
    for r in tables["heave"]:
        assert isclose(float(r["G"]), 100*(1-float(r["p_P"])/float(r["r_P"])), abs_tol=1e-10)
    assert Counter(r["base"] for r in tables["fixed"]) == {"rail_pitch": 80, "vessel_pitch": 79}
    for r in tables["fixed"]:
        assert float(r["loss_N"]) == float(r["P_of_jQ_N"])-float(r["P_of_jP_N"]) >= 0
    assert sum(r["j_Q"] != r["j_P"] for r in tables["fixed"]) == 96
    for k, phase in (("C25D10", 255), ("C15D10", 270)):
        vals = [r for r in tables["rail"] if r["mount"] == k]
        assert sorted(float(r["phase"]) for r in vals) == list(range(0, 360, 15))
        peak, = [r for r in vals if r["max_P"] == "True"]
        assert float(peak["phase"]) == phase and peak == max(vals, key=lambda r: float(r["P_N"]))
    n = sum(int(r["n"]) for r in tables["speeds"])
    changed = sum(int(r["changed"]) for r in tables["speeds"])
    choices = {(r["j_Q"], k):int(v) for r in tables["matrix"] for k, v in r.items() if k != "j_Q"}
    assert len(choices) == 144 and sum(choices.values()) == n == 3919
    assert sum(v for (q, p), v in choices.items() if q != p) == changed == 2452
    common = [r for r in tables["sensitivity"] if r["sample"] == "common"]
    assert {int(r["threshold_um"]) for r in common} == {0, 10, 50, 100}
    assert {(r["pairs"], r["arrivals"], r["fixed_n"]) for r in common} == {("47025", "3916", "157")}


def verify(folder, archive):
    meta = json.loads((folder/"figure.json").read_text())
    assert meta["width_mm"] == 181.35 and meta["dpi"] == 600 and meta["font"] == "Times New Roman"
    expected = {name+"."+ext for name in SHEETS for ext in ["pdf", "png"]}
    expected.update(k+".csv" for k in CSV_ROWS)
    assert set(meta["outputs"]) == expected
    assert {p.name for p in folder.iterdir() if p.suffix in {".csv", ".pdf", ".png"}} == expected
    assert "pics/mount_selection_loss/plot.py" in meta["inputs"]
    for group, base in [("inputs", ROOT), ("selection_inputs", archive), ("outputs", folder)]:
        for name, sha in meta[group].items():
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            assert digest_of(base/name) == sha, (group, name)
    faces = set()
    for name in sorted(SHEETS):
        faces.update(check_sheet(folder/name, meta["width_mm"]))
    tables = {k: records(folder, k) for k in CSV_ROWS}
    assert {k: len(v) for k, v in tables.items()} == CSV_ROWS
    check_data(tables)
    print(f"{len(SHEETS)} vector PDFs at 181.35 mm, 600 dpi PNGs and {len(tables)} tables verified.")
    print("Source and output hashes match. Embedded fonts", *sorted(faces))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    parser.add_argument("--archive", type=Path, default=ROOT/"data/mount_selection_loss")
    args = parser.parse_args()
    verify(args.folder, args.archive)
