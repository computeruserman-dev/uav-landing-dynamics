"""Independent four-leg integration in absolute pad coordinates for selected transients."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import itertools
import json
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

from records import read_csv, write_csv
from study import ROOT

CONFIG = json.loads((ROOT / "config/ijass/recheck.json").read_text())
FEET = ((.1191, .1208), (-.1191, .1208), (-.1191, -.1208), (.1191, -.1208))
M, MP, G, K, A = 2.35, 4.70, 9.81, 2500., 1/3
IX, IY = .0308, .0354


def run(spec, step):
    """Use an absolute pad displacement, a real-valued sinusoidal particular solution and all moments."""
    base, speed, ms, mount, phase = spec
    spec_in = CONFIG[base]
    w, b = spec_in["omega_rad_s"], spec_in["heave_m"]
    pitch, lead = spec_in["pitch_rad"], radians(spec_in["pitch_lead_deg"])
    tmax = CONFIG["diagnostic_window_s"]
    phi = radians(phase)
    wp = 2 * pi * 125 / int(mount[1:3])
    k = MP * wp**2
    c = 2 * MP * wp * int(mount[4:]) / 100
    # Absolute pad p obeys mp*p'' + c*p' + k*p = k*b + c*b' before contact.
    h, d = k - MP*w*w, w*c
    pc = b*(h*k + d*d)/(h*h + d*d)
    ps = b*d*(k - h)/(h*h + d*d)
    bound = sqrt(pc**2 + ps**2) + .1191*pitch
    assert speed > w*bound

    def gap(t, x):
        angle = w*t + phi
        return -speed*t - pc*cos(angle) - ps*sin(angle) - x*pitch*cos(angle + lead)

    radius = 1.01*bound/speed
    tc = min(brentq(gap, -radius, radius, args=(x,), xtol=1e-15) for x in (-.1191, .1191))
    ang = w*tc + phi
    start = [-speed*tc, -speed, 0., 0., 0., 0., pc*cos(ang) + ps*sin(ang),
             w*(-pc*sin(ang) + ps*cos(ang))]
    taper = ms / 1000

    def rhs(t, u):
        z, v, theta, q, roll, r, p, pd = u
        a = ang + w*t
        f = mx = my = 0.
        for x, y in FEET:
            penetration = p - z + x*(pitch*cos(a + lead) - theta) + y*roll
            rate = pd - v + x*(-w*pitch*sin(a + lead) - q) + y*r
            load = K*max(0., penetration)*max(0., 1 + A*rate)
            f += load
            mx -= y*load
            my += x*load
        acc = -G * (t/taper if t < taper else 1.)
        rp = k*(b*cos(a) - p) + c*(-w*b*sin(a) - pd)
        return v, f/M + acc, q, my/IY, r, mx/IX, pd, (rp-f)/MP

    blocks = []
    for t0, t1 in ([(0., taper), (taper, tmax)] if taper else [(0., tmax)]):
        sol = solve_ivp(rhs, (t0, t1), start, method=CONFIG["solver"], max_step=step,
                        rtol=CONFIG["rtol"], atol=CONFIG["atol"], dense_output=True)
        assert sol.success
        start = sol.y[:, -1]
        blocks.append(sol.sol)

    time = np.linspace(0, tmax, round(tmax/CONFIG["probe_spacing_s"]) + 1)
    state = np.empty((8, len(time)))
    for sol in blocks:
        use = (time >= sol.t_min) & (time <= sol.t_max)
        state[:, use] = sol(time[use])
    assert np.max(abs(state[4:6])) < 1e-10

    def metrics(t, u=None):
        if u is None:
            u = blocks[int(taper > 0 and t > taper)](t)
        z, v, theta, q, roll, r, p, pd = u
        a = ang + w*t
        n = depth = 0.
        for x, y in FEET:
            length = np.maximum(0., p - z + x*(pitch*np.cos(a + lead) - theta) + y*roll)
            closing = pd - v + x*(-w*pitch*np.sin(a + lead) - q) + y*r
            depth += length/4
            n += K*length*np.maximum(0., 1 + A*closing)
        s = b*np.cos(a) - p
        ds = -w*b*np.sin(a) - pd
        return n, depth, s*1000, ds, MP*G + k*s + c*ds

    samples = metrics(time, state)
    # Refine observed local maxima, checking endpoints too. A 50 us search can miss grazing.
    def peak(i):
        x = samples[i]
        j = int(np.argmax(x))
        if 0 < j < len(x)-1:
            res = minimize_scalar(lambda t: -metrics(t)[i], method="bounded",
                                  bounds=(time[j-1], time[j+1]), options={"xatol": 1e-14})
            assert res.success
            return float(-res.fun), float(res.x)
        return float(x[j]), float(time[j])

    force, tp = peak(0)
    stroke, ts = peak(2)
    reaction, tr = peak(4)
    j = int(np.argmax(samples[2]))
    if 0 < j < len(time)-1:
        tzero = brentq(lambda t: metrics(t)[3], time[j-1], time[j+1], xtol=1.e-14)
        assert abs(metrics(tzero)[2] - stroke) < 1.e-9
        ts = tzero
    return dict(tc_s=tc, P_N=force, P_s=tp, down_mm=stroke, down_s=ts, R_N=reaction, R_s=tr)


def cases():
    for base, v, ms, designs, phases in CONFIG["controls"]:
        yield from ((base, v, ms, m, p) for m, p in itertools.product(designs, phases))
    for p in range(0, 360, 5):
        yield (*CONFIG["guide_check"], p)


def independent(spec):
    a, b = [run(spec, h) for h in CONFIG["max_step_s"]]
    return dict(**b, **{"step_" + k: abs(a[k] - b[k]) for k in ["P_N", "down_mm", "R_N", "tc_s"]})


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--records", type=Path, help="Compare to archived full-window records")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--guide-comparison", action="store_true",
                   help="Check every mount and angle in the post-review rail trade-off example")
    mode.add_argument("--fine-comparison", type=Path, metavar="ADDED_RECORDS",
                      help="Check the added rail stroke angles and vessel P contenders")
    args = p.parse_args()
    if args.fine_comparison and not args.records:
        p.error("--fine-comparison also requires the primary --records directory")
    if args.fine_comparison:
        specs = [("rail_pitch", 1.5, 80, "C25D10", i) for i in range(360) if i % 5]
        specs.extend(("vessel_pitch", .075, 60, m, i)
                     for m in ("C10D50", "C15D50") for i in range(360))
        assert len(specs) == 1008
    elif args.guide_comparison:
        specs = [("rail_pitch", .3, 80, f"C{f}D{z}", angle)
                 for f, z, angle in itertools.product((10, 15, 20, 25), (10, 25, 50), range(0, 360, 5))]
        assert len(specs) == 864
    else:
        specs = list(cases())
    set_of_specs = set(specs)
    assert len(specs) == len(set(specs))
    data = {}
    if args.records:
        files = sorted(args.records.glob("*.csv.gz"))
        if args.fine_comparison:
            files.append(args.fine_comparison)
        for f in files:
            for r in read_csv(f):
                key = (r["base"], float(r["V"]), float(r["ms"]), r["mount"], float(r["phase"]))
                if key in set_of_specs:
                    assert key not in data
                    data[key] = r
        assert len(data) == len(specs)
    rows = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for spec, results in zip(specs, pool.map(independent, specs)):
            row = dict(zip(("base", "V", "ms", "mount", "phase"), spec))
            row.update(results)
            if data:
                r = data[spec]
                row.update(pair_id=r["pair_id"], status=r["status"],
                           observed_P_N=r["P"], observed_P_s=r["P_s"], observed_down_mm=r["s_max_mm"],
                           observed_R_N=r["R_max"])
                # Keep window mismatches visible, including any later full-record peak.
                for key, col in [("P_N", "P"), ("down_mm", "s_max_mm"), ("R_N", "R_max")]:
                    row["minus_full_" + key] = results[key] - float(r[col])
            rows.append(row)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write_csv(args.out, rows)
    print("Transient comparisons", len(rows))
    for k in ("P_N", "down_mm", "R_N"):
        print(k, "max absolute step difference", max(r["step_" + k] for r in rows))


if __name__ == "__main__":
    main()
