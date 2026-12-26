"""Recompute Fig. 2 contact times and the work at each end of the massless legs."""
import argparse
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

from records import read_csv, write_csv
from transient import CONFIG, A, G, IY, K, M, MP, FEET

# Left-right symmetry is exact for the two zero-roll examples, without lateral offsets.
LEVER = np.array([FEET[0][0], FEET[1][0]])
KP, CP = MP*(10*pi)**2, 2*.1*MP*10*pi
WAVE = CONFIG["rail_pitch"]
OMEGA, B = WAVE["omega_rad_s"], WAVE["heave_m"]
PITCH, LEAD = WAVE["pitch_rad"], radians(WAVE["pitch_lead_deg"])


def recompute(root, which, h):
    def selected(stem):
        return [r for r in read_csv(root / (stem+".csv"))
                if r["example"] == which and r["mount"] == "C25D10"]

    case, = selected("cases")
    speed, duration = float(case["V"]), float(case["ms"])/1000
    angle = radians(float(case["phase"]))
    free = -MP*OMEGA**2*B / (KP-MP*OMEGA**2+1j*OMEGA*CP)

    def approach(t, x):
        a = angle + OMEGA*t
        return -speed*t - B*cos(a) + (free*np.exp(1j*a)).real - x*PITCH*cos(a+LEAD)

    tc = min(brentq(approach, -.01, .01, args=(x,), xtol=1e-15) for x in LEVER)
    assert abs(tc-float(case["tc_s"])) < 1e-12
    angle += OMEGA*tc
    s0 = free*np.exp(1j*angle)
    initial = [-speed*tc, -speed, 0., 0., s0.real, -OMEGA*s0.imag, 0., 0., 0., 0.]

    def contact(t, y):
        z, v, theta, q, s, ds = y[:6]
        a = angle+OMEGA*t
        height = B*cos(a)-s + LEVER*PITCH*cos(a+LEAD)
        dw = -OMEGA*B*sin(a)-ds - LEVER*OMEGA*PITCH*sin(a+LEAD)
        du = v+LEVER*q
        gap = z+LEVER*theta-height
        length = np.maximum(0., -gap)
        load = K*length*np.maximum(0., 1+A*(dw-du))
        return gap, dw, du, load

    def rhs(t, y):
        gap, dw, du, load = contact(t, y)
        total = 2*load.sum()
        net = -M*G*min(t/duration, 1.)
        dds = -OMEGA**2*B*cos(angle+OMEGA*t)+(total-KP*y[4]-CP*y[5])/MP
        loss = 2*np.dot(load-K*np.maximum(0., -gap), dw-du)
        return (y[1], (total+net)/M, y[3], 2*LEVER@load/IY, y[5], dds,
                2*load@dw, 2*load@du, loss, net*y[1])

    blocks = []
    for t0, t1 in ((0., duration), (duration, .12)):
        sol = solve_ivp(rhs, (t0, t1), initial, method="DOP853", rtol=2e-12,
                        atol=2e-14, max_step=h, dense_output=True)
        assert sol.success
        blocks.append(sol.sol)
        initial = sol.y[:, -1]

    def state(t):
        return blocks[int(t > duration)](t)

    def at(t):
        return contact(t, state(t))

    def local_peak():
        t = float(case["P_s"])
        res = minimize_scalar(lambda t: -2*at(t)[3].sum(), method="bounded",
                              bounds=(t-.001, t+.001), options={"xatol": 1.e-14})
        assert res.success and abs(res.fun+float(case["P_N"])) < 2e-6
        assert abs(res.x-t) < 1.e-7
        return res.x, -res.fun

    tp, peak = local_peak()
    row = dict(example=which, pair_id=case["pair_id"], step_limit_s=h,
               tc_s=tc, P_s=tp, P_N=peak)
    if which == "return":
        events = selected("events")
        assert [(int(r["before"]), int(r["after"])) for r in events] == [
            (0, 6), (6, 15), (15, 9), (9, 0), (0, 9), (9, 15)]
        # The last strike on return and the first strike do not coincide.
        for name, idx, foot in (("release", 3, 0), ("front", 4, 0), ("rear", 5, 1)):
            event = events[idx]
            t = float(event["t_s"])
            x = brentq(lambda ts: at(ts)[0][foot], t-.0001, t+.0001, xtol=1e-14)
            assert abs(x-t) < 1e-8
            assert (at(x)[1][foot]-at(x)[2][foot] > 0) == (name != "release")
            row[name+"_s"] = x
            row[name+"_deg"] = np.degrees(angle+OMEGA*x) % 360
            assert abs(row[name+"_deg"]-float(event["actual_deg"])) < 1e-5
        row["rear_gap_at_front_m"] = at(row["front_s"])[0][1]
        assert row["rear_gap_at_front_m"] > 0 and row["release_s"] < row["front_s"] < row["rear_s"] < tp
        return row

    first = selected("cycles")[0]
    assert first["episode"] == first["cycle"] == "1" and first["closure"] == "1"
    t = float(first["end_s"])
    trough = brentq(lambda ts: np.mean(at(ts)[1]-at(ts)[2]), t-.001, t+.001, xtol=1e-14)
    assert abs(trough-t) < 1.e-7
    samples = [at(x) for x in np.linspace(trough, tp, 1001)]
    gaps, dw, du, loads = (np.array(x) for x in zip(*samples))
    assert np.max(gaps) < 0 and np.min(loads) > 0 and np.max(dw) < 0
    assert np.all(np.mean(du[1:], axis=1) < np.mean(dw[1:], axis=1))
    y0, y1 = state(trough), state(tp)
    pad, body, diss, external = (y1-y0)[6:]
    leg = K*np.sum(gaps[-1]**2-gaps[0]**2)
    spring = .5*KP*(y1[4]**2-y0[4]**2)
    kinetic = .5*(M*(y1[1]**2-y0[1]**2)+IY*(y1[3]**2-y0[3]**2))
    assert abs(pad-body-leg-diss) < 1e-10
    assert abs(body+external-kinetic) < 1e-10
    row.update(trough_s=trough, shallowest_m=-np.max(gaps), max_pad_rate_m_s=np.max(dw),
               initial_s_m=y0[4], final_s_m=y1[4], du_mean_m=y1[0]-y0[0],
               dw_mean_m=B*(cos(angle+OMEGA*tp)-cos(angle+OMEGA*trough))-y1[4]+y0[4],
               W_pad_J=pad, W_on_body_J=body, dissipation_J=diss, leg_elastic_change_J=leg,
               stroke_elastic_change_J=spring, weight_thrust_J=external, kinetic_change_J=kinetic,
               leg_balance_J=pad-body-leg-diss, airframe_balance_J=body+external-kinetic)
    return row


def check(root, target):
    target.mkdir(parents=True)
    for which in ("contact", "return"):
        rows = [recompute(root, which, h) for h in (.00025, .000125, .0000625)]
        for a, b in zip(rows, rows[1:]):
            for k in a:
                if k not in ("example", "pair_id", "step_limit_s"):
                    assert abs(a[k]-b[k]) < (1e-6 if k.endswith(("_deg", "_N", "_m_s")) else 1e-8), k
        write_csv(target / (which+".csv"), rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("examples", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    check(args.examples, args.target)
