"""Small cases whose decisions and contact boundaries are known exactly."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import (
    boolean,
    check_peaks,
    decide,
    direction,
    indexed,
    number,
    options,
    passes,
    phase_value,
    quantile,
    reversal,
    select,
)
from valleys import partition


def history(phase, mount, p, ok=True):
    force = {
        "Q": p,
        "P": p,
        "leg_mm": 20.0,
        "s_max_mm": 25.0,
        "s_min_mm": -20.0,
        "R_min": 0.0 if ok else -0.001,
    }
    return {
        "base": "rail_pitch",
        "V": 0.3,
        "ms": 80,
        "phase": phase,
        "mount": mount,
        "status": "complete",
        "p": force,
        "p_P": p,
        "Qp_0": p,
        "rev": False,
        "G": 1.0,
        "pair_id": str(phase) + mount,
    }


class Choice(unittest.TestCase):
    def test_actual_cost(self):
        x = select({"A": (10, 30), "B": (11, 20), "C": (12, 21)})
        self.assertEqual((x["j_Q"], x["j_P"], x["loss_N"], x["loss_pct"]), ("A", "B", 10, 50))
        self.assertAlmostEqual(x["saving_pct"], 100 / 3)
        self.assertNotEqual(x["loss_N"], 21 - 20)
        self.assertAlmostEqual(quantile([1, 2, 3, 4], 0.95), 3.85)

    def test_limits_and_near_optimality(self):
        r = history(0, "A", 200)
        self.assertTrue(passes(r["p"], "eligible"))
        r["p"]["R_min"] = -0.01
        self.assertFalse(passes(r["p"], "eligible"))
        self.assertTrue(passes(r["p"], "relaxed"))
        self.assertEqual(select({"A": (0, 1e-8)})["loss_N"], 0)
        self.assertIsNone(select({"A": (0, 1e-7)})["loss_pct"])
        self.assertEqual(select({})["status"], "empty")
        t = select({"B": (100, 150), "A": (100, 180), "C": (101, 120)})
        self.assertEqual(t["j_Q"], "A")
        self.assertEqual(t["bp0_Q"], "A|B")
        self.assertTrue(t["bp50_disjoint"])
        self.assertFalse(t["bp100_disjoint"])
        self.assertEqual((t["bp100_min_N"], t["bp100_max_N"]), (0, 60))

    def test_input_guards(self):
        self.assertFalse(boolean("False"))
        with self.assertRaises(KeyError):
            boolean("")
        for value in ("", "NaN", "inf"):
            with self.assertRaises(ValueError):
                number(value)
        self.assertIsNone(phase_value({"base": "stationary", "phase": ""}))
        self.assertEqual(phase_value({"base": "rail_pitch", "phase": "0"}), 0.0)
        with self.assertRaises(AssertionError):
            phase_value({"base": "stationary", "phase": "0"})
        with self.assertRaises(ValueError):
            indexed([history(0, "A", 20)] * 2, ["phase", "mount"])
        check_peaks({"Q": 10, "P1": 12, "P": 12})
        for q, e, p in [(11, 10, 12), (10, 12, 11)]:
            with self.assertRaises(AssertionError):
                check_peaks({"Q": q, "P1": e, "P": p})

    def test_intersection_before_ranking(self):
        g = [history(0, "A", 10), history(15, "A", 30), history(0, "B", 21), history(15, "B", 21)]
        self.assertEqual(decide(g, "eligible", True)["P_of_jP_N"], 21)
        g[2]["p"]["R_min"] = -1
        self.assertEqual(decide(g, "eligible", True)["P_of_jP_N"], 30)
        g[1]["p"]["R_min"] = -1
        self.assertTrue(options(g[::2], "eligible") and options(g[1::2], "eligible"))
        self.assertEqual(decide(g, "eligible", True)["status"], "no_common_feasible_mount")
        g[0]["status"] = "numerical_unresolved"
        self.assertEqual(decide(g, "all", True)["status"], "incomplete")


class Events(unittest.TestCase):
    def test_strict_valley(self):
        for depth, expected in [(0.05, 10), (0.049999, 20)]:
            g = [
                (1, 1, 10, 0.01, depth, 0.0, 1),
                (1, 2, 20, 0.02, 0.4, 0.2, 1),
                (1, 3, 19, 0.03, 0.4, 0.0, 0),
            ]
            self.assertEqual(partition(g, 0.05)[0], expected)
            for threshold in (0, 0.01, 0.05, 0.1):
                self.assertEqual(partition(g, threshold)[2:4], (20, 1))

    def test_release_and_truncation(self):
        # Zero force inside the geometric episode cannot substitute for release.
        self.assertEqual(partition([(1, 1, 0, 0.0, 0.0, 0.0, 0)], 0.05)[1], False)
        g = [(1, 1, 10, 0.01, 0.005, 0.0, 2), (2, 1, 20, 0.03, 0.5, 0.0, 0)]
        self.assertEqual(partition(g, 0.1), (10, True, 20, 2, 1, 0.03))
        g = [(1, 1, 10, 0.01, 0.005, 0.0, 1), (1, 2, 0, 0.02, 0.005, 0.0, 0)]
        self.assertFalse(partition(g, 0.1)[1])

    def test_dead_band(self):
        self.assertEqual([direction(x) for x in (-0.5, 0.5)], [0, 0])
        self.assertIsNone(reversal(2, -2, -2, -2))
        self.assertTrue(reversal(2, -2, 1, -1))
