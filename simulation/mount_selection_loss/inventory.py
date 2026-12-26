"""Bind the H078 payload to H077 and to the exact analysis and replay sources."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(1048576), b""):
            h.update(data)
    return h.hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--create", action="store_true", help="Seal a fresh result directory once")
    args = cli.parse_args()
    out = args.out
    meta = out / "manifest.json"
    sums = out / "SHA256SUMS"
    body = {
        "study": "H078",
        "review_base": "5199ed65636bb14748cbedb2bd671ed8ec643b68",
        "manuscript_sha256": digest(ROOT / "paper/landing_envelope/uav_landing.pdf"),
        "archive": "data/landing_envelope",
        "archive_commit": "77306eaea768784ccfbf8a001eb7c955b6d6cd9c",
        "archive_list_sha256": digest(args.archive / "SHA256SUMS"),
        "sources_sha256": {str(p.relative_to(ROOT)): digest(p) for p in sorted(HERE.rglob("*.py"))},
        "population": "regular, accepted final and previous attempt IDs at a common window",
        "rules": ["eligible", "relaxed", "all"],
        "eligible": {"P_N_max": 200, "leg_mm_max": 20, "s_mm_min": -20, "s_mm_max": 25, "R_N_min": 0},
        "relaxed": "Omit the lower reaction bound only",
        "all": "All numerically resolved candidates",
        "quantiles": "linear interpolation on (n-1)p",
        "near_optimal_fraction": [0, 0.005, 0.01],
        "dead_band_pct": [-0.5, 0.5],
        "fall_um": [0, 10, 50, 100],
        "replay": {"base": "rail_pitch", "V_m_s": 0.30, "ms": 80, "phase_deg": [0, 255, 270],
                   "modes": ["rigid", "C25D10", "C15D10"], "extra_half_step_deg": 0},
        "controls": ["L01", "L03", "L04", "B03", "L03_cosine_80"],
        "units": "N, mm, J, s, degrees, m/s for V and ms for decay unless specified",
    }
    expected = json.dumps(body, indent=2, sort_keys=True) + "\n"
    if args.create:
        if sums.exists() or meta.exists() or not (out / "rail_case_phase.csv").is_file():
            cli.error("Provide fresh merged analysis and replay outputs")
        meta.write_text(expected)
    if meta.read_text() != expected:
        cli.error("Source hashes, historical inputs or study settings differ")
    entries = [f"{digest(p)}  {p.relative_to(out)}\n" for p in sorted(out.rglob("*"))
               if p.is_file() and p != sums]
    if args.create:
        sums.write_text("".join(entries))
    if sums.read_text() != "".join(entries):
        cli.error("Output hashes or file list differ")
    print(f"{len(entries)} H078 entries verified")


if __name__ == "__main__":
    main()
