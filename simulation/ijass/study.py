"""Reproduce the moving grid and two interleaved phase sets in a fresh directory."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "config/ijass/phase.json"
CFG = json.loads(PLAN.read_text())


def digest(content):
    return hashlib.sha256(content).hexdigest()


def materialize(folder, source=None):
    """Check every byte before loading the small, fixed solver dependency."""
    revision = CFG["solver_revision"]
    for rel, expected in CFG["inputs_sha256"].items():
        dst = folder / rel
        if dst.is_file():
            buf = dst.read_bytes()
        elif source:
            buf = (source / rel).read_bytes()
        else:
            buf = subprocess.check_output(["git", "show", revision + ":" + rel], cwd=ROOT)
        if digest(buf) != expected:
            raise ValueError("Solver dependency changed at " + rel)
        if not dst.exists():
            dst.parent.mkdir(exist_ok=True, parents=True)
            dst.write_bytes(buf)


def solver(work):
    model = work / "model"
    for rel, expected in CFG["inputs_sha256"].items():
        if digest((model / rel).read_bytes()) != expected:
            raise ValueError("Unexpected dependency at " + rel)
    sys.path.insert(0, str(model / "simulation/landing_envelope"))
    import run
    assert run.ROOT == model
    assert run.D["regular_inputs"][1:] == CFG["carriers"]
    assert run.D["illustrative_limits"] == CFG["primary_limits"]
    assert run.D["moving_phase_deg"] == list(range(0, 360, 15))
    assert sorted(CFG["phase_offset_deg"].values()) == [0, 5, 10]
    assert run.G["shallow_mm"] == [u / 1000 for u in CFG["shallow_valley_um"]]
    return run


def grid(run, name):
    angles = [x + CFG["phase_offset_deg"][name] for x in run.D["moving_phase_deg"]]
    rows = list(run.matrix(CFG["carriers"], run.D["speed_m_s"], run.D["decay_ms"],
                           angles, run.MOUNTS))
    assert len(rows) == len({r["pair_id"] for r in rows}) == 46080
    assert len({r["arrival_id"] for r in rows}) == 3840
    assert all((r["mass"], r["k"], r["alpha"], r["shape"]) ==
               (CFG["reference_mass_kg"], CFG["reference_leg_N_m"],
                CFG["reference_leg_rate_s_m"], CFG["reference_thrust"]) for r in rows)
    return rows


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--source", type=Path, help="An existing export of the pinned revision")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--plan-only", action="store_true")
    p.add_argument("--grid", choices=list(CFG["phase_offset_deg"]))
    args = p.parse_args()
    if args.workers <= 0:
        p.error("workers must be positive")
    w = args.work.resolve()
    w.mkdir(exist_ok=args.resume, parents=True)
    lock = w / "study.json"
    files = {f.name: digest(f.read_bytes()) for f in [PLAN, Path(__file__)]}
    if lock.exists():
        if files != json.loads(lock.read_text()):
            raise ValueError("Study changed. Use a new directory.")
    elif args.resume:
        p.error("No study to resume")
    else:
        lock.write_text(json.dumps(files, indent=2) + "\n")
    materialize(w / "model", args.source)
    run = solver(w)
    run.init(w)
    names = [args.grid] if args.grid else list(CFG["phase_offset_deg"])
    for name in names:
        rows = grid(run, name)
        print(name, len(rows), "planned pairs", flush=True)
        if not args.plan_only:
            run.stage(w, name, rows, args.workers)


if __name__ == "__main__":
    main()
