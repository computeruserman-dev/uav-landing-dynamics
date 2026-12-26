"""Rebuild the two carrier inputs in Table 1 without importing the landing solver."""
import argparse
import cmath
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[3]
PAPER = ROOT / "paper/ijass"


def inputs(bundle, path):
    """Use the same inputs as the reviewed solver, including in an offline copy."""
    plan = (ROOT / "config/ijass/phase.json").read_bytes()
    assert plan == bundle.read("config/ijass/phase.json")
    raw = bundle.read("solver/" + path)
    assert sha256(raw).hexdigest() == json.loads(plan)["inputs_sha256"][path]
    return json.loads(raw)


def rail(cfg):
    # Coordinates are carbody heave and pitch, then heave and pitch of each bogie.
    # Suspension properties from item 14, model A, are combined across the two sides.
    k = 2 * math.pi / cfg["wavelength_m"]
    w = k * cfg["speed_m_s"]
    a = cfg["track_peak_m"]
    half_spacing, half_axles = 9.50, 1.28
    p = 2.20e6 + 1j * w * 26.10e3
    s = 1.20e6 + 1j * w * 34.44e3
    mc, jc, mb, jb = 34000., 1963840., 3200., 2048.
    basis = np.eye(6)
    dynamic = -w**2 * np.diag([mc, jc, mb, jb, mb, jb]).astype(complex)
    rhs = np.zeros(6, dtype=complex)
    for centre, index in ((half_spacing, 2), (-half_spacing, 4)):
        shape = basis[0] + centre * basis[1] - basis[index]
        dynamic += s * np.outer(shape, shape)
        for axle in (half_axles, -half_axles):
            shape = basis[index] + axle * basis[index + 1]
            dynamic += p * np.outer(shape, shape)
            rhs += p * shape * a * cmath.exp(1j * k * (centre + axle))
    heave, pitch = np.linalg.solve(dynamic, rhs)[:2]

    # Compare the direct six-coordinate solve to both reduced channels in S1.1.
    def reduced(inertia, excitation):
        det = (2*s - inertia*w**2) * (2*p + s - mb*w**2) - 2*s**2
        return 4*s*p*excitation / det

    u = a * math.cos(k * half_axles)
    even = u * math.cos(k * half_spacing)
    odd = 1j * u * math.sin(k * half_spacing)
    assert abs(heave - reduced(mc, even)) < 1e-15
    assert abs(pitch - reduced(jc / half_spacing**2, odd) / half_spacing) < 1e-15
    for angle in range(0, 360, 5):
        rot = cmath.exp(1j * (math.radians(angle) - cmath.phase(heave)))
        y = np.linalg.solve(dynamic, rhs * rot)
        np.testing.assert_allclose(y[:2], [heave * rot, pitch * rot], atol=1e-15, rtol=0)
    return w, heave, pitch


def vessel(cfg, file):
    raw = file.read_bytes()
    if sha256(raw).hexdigest() != cfg["sha256"]:
        raise ValueError("The supplied MAT file differs from the pinned MSS source")
    v = loadmat(BytesIO(raw), struct_as_record=False, squeeze_me=False)["vessel"][0, 0]
    r = v.motionRAO[0, 0]
    i, j, k = (n - 1 for n in cfg["motionRAO_indices_1_based"])
    assert v.velocities.size == 1 and v.velocities.flat[k] == cfg["speed_m_s"]
    assert v.headings.flat[j] == cfg["heading_rad"]
    assert r.w.flat[i] == cfg["omega_rad_s"]

    def read(cells, mode):
        # MSS stores one cell per motion and can omit the singleton speed axis.
        grid = cells.flat[mode - 1]
        if grid.ndim == 2:
            grid = grid[..., None]
        return float(grid[i, j, k])

    for mode, field in ((3, "down_m_per_m"), (4, "roll_rad_per_m"), (5, "pitch_rad_per_m")):
        assert read(r.amp, mode) == cfg[field]
    for mode, field in ((3, "down_phase_rad"), (5, "pitch_phase_rad")):
        assert read(r.phase, mode) == cfg[field]
    a = cfg["incident_amplitude_m"]
    heave = -a * cmath.rect(read(r.amp, 3), read(r.phase, 3))
    pitch = a * cmath.rect(read(r.amp, 5), read(r.phase, 5))
    return float(r.w.flat[i]), heave, pitch


def check_row(name, motion, tex):
    w, heave, pitch = motion
    lead = math.degrees(cmath.phase(pitch / heave))
    for angle in range(0, 360, 5):
        phi = math.radians(angle)
        rot = cmath.exp(1j * (phi - cmath.phase(heave)))
        assert abs(rot * heave - cmath.rect(abs(heave), phi)) < 1e-14
        actual = math.degrees(cmath.phase((rot * pitch) / (rot * heave)))
        assert abs(actual - lead) < 1e-10
    row = f"{name} & {w:.6f} & {1000*abs(heave):.5f} & {1000*abs(pitch):.5f} & {lead:.3f} &"
    assert tex.count(row) == 1, row
    print(row, "72 rotations checked")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("supply_mat", type=Path, help="Local MSS supply.mat for item 15")
    args = parser.parse_args()
    with ZipFile(PAPER / "uav_landing_sources.zip") as z:
        tex = (PAPER / "model.tex").read_bytes()
        assert tex == z.read("paper/ijass/model.tex")
        rail_cfg = inputs(z, "config/rail_pilot/benchmark.json")
        ship_cfg = inputs(z, "config/ship_landing/regular.json")
    check_row("Railcar", rail(rail_cfg["rail"]), tex.decode("utf-8"))
    check_row("Vessel", vessel(ship_cfg, args.supply_mat), tex.decode("utf-8"))
