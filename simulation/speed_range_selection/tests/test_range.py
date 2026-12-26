"""Synthetic cases for minimax selection and the two-grid diagnostics."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import export, grids, nested, phase_gaps, rank, shortlist, summarize


def observation(mount, v, phase, q, p, **changes):
    pid = f"{mount}-{v}-{phase}"
    run = dict(Q=q, P=p, Q_s=.01, P_s=.01 if q == p else .02, tie=False, dt=.001, window=16,
               s_max_mm=25, s_min_mm=-20, leg_mm=20, R_min=0, peak_episode=1,
               peak_cycle=1 if q == p else 2, attempt_id=pid + "-a")
    run.update(changes)
    return dict(status="complete", mount=mount, V=v, phase=phase, pair_id=pid,
                p=run, p0=dict(run, dt=.002, attempt_id=pid + "-b"))


def scores(rows, grid="p"):
    return {m: summarize([r for r in rows if r["mount"] == m], grid)
            for m in sorted({r["mount"] for r in rows})}


class SelectionTest(unittest.TestCase):
    def setUp(self):
        self.rows = [
            observation(mount, v, 0, p, p)
            for mount, series in (("A", [10, 30]), ("B", [30, 10]), ("C", [21, 21]))
            for v, p in enumerate(series, 1)
        ]

    def test_compromise_can_lose_at_both_speeds(self):
        for v, winner in ((1, "A"), (2, "B")):
            single = [r for r in self.rows if r["V"] == v]
            self.assertEqual(rank(scores(single), v)["j_P"], winner)
        self.assertEqual(rank(scores(self.rows), 2)["j_P"], "C")

    def test_known_rejection_and_unknown(self):
        other = observation("C", 2, 90, 10, 12, s_max_mm=25.001)
        rows = self.rows + [other]
        self.assertEqual(rank(scores(rows), 2)["feasible"], "A|B")
        other["status"] = "numerical_unresolved"
        s = scores(rows)
        self.assertEqual(s["C"]["failing"], 0)
        self.assertEqual(s["C"]["unknown"], 1)
        self.assertEqual(rank(s, 2), {"status": "incomplete"})
        self.assertEqual(rank(s, 2, {"B"}), {"status": "incomplete"})

    def test_no_feasible_design(self):
        for r in self.rows:
            if r["V"] == 2:
                r["p"]["R_min"] = -1e-8
        self.assertEqual(rank(scores(self.rows), 2)["status"], "empty")

    def test_limit_equality_passes_and_each_violation_counts(self):
        self.assertEqual(shortlist(scores(self.rows)), {"A", "B", "C"})
        r = observation("X", 1, 0, 10, 201, leg_mm=21, s_min_mm=-21, s_max_mm=26, R_min=-1)
        s = scores([r])["X"]
        self.assertEqual(s["failing"], 1)
        self.assertEqual([n for key, n in s.items() if key.endswith("_violations")], [1] * 5)

    def test_equal_choices_do_not_imply_equal_force(self):
        result = rank(scores([observation("A", 1, 0, 20, 25), observation("B", 1, 0, 22, 27)]), 1)
        self.assertEqual(result["j_P"], result["j_Q"])
        self.assertFalse(result["equal"])
        self.assertTrue(result["top"])

    def test_phase_matched_gaps_differ_from_loss(self):
        rows = [observation("A", 1, 0, 8, 9), observation("A", 1, 90, 7, 18),
                observation("B", 1, 0, 10, 12), observation("B", 1, 90, 8, 9)]
        s = scores(rows)
        self.assertEqual(s["A"]["Q_pair_id"], "A-1-0")
        self.assertEqual(s["A"]["P_attempt_id"], "A-1-90-a")
        result = rank(s, 1)
        gap = phase_gaps(rows, result["j_Q"], result["j_P"])
        self.assertEqual(result["loss_N"], 6)
        self.assertEqual(result["loss_pct"], 50)
        self.assertAlmostEqual(result["saving_pct"], 100 / 3)
        self.assertEqual((gap["min_same_phase_N"], gap["max_same_phase_N"]), (-3, 9))

    def test_ties_and_near_ties(self):
        tied = [observation(m, 1, 0, p, p) for m, p in (("C", 10.08), ("B", 10), ("A", 10))]
        tied.append(observation("B", 1, 90, 10, 10))
        s = scores(tied)
        self.assertEqual(s["B"]["P_phase"], "0|90")
        r = rank(s, 1)
        self.assertEqual(r["j_P"], "A")
        self.assertEqual(r["bp0_P"], "A|B")
        self.assertEqual(r["bp50_P"], "A|B")
        self.assertEqual(r["bp100_P"], "A|B|C")

    def test_near_zero_denominator(self):
        result = rank(scores([observation("X", 1, 0, 0, 1e-7)]), 1)
        self.assertIsNone(result["loss_pct"])
        self.assertIsNone(result["saving_pct"])

    def test_prefix_sets_and_maxima(self):
        self.rows[-1]["p"]["R_min"] = -1
        final = shortlist(scores(self.rows))
        previous = None
        for vmax in (1, 2):
            s = scores([r for r in self.rows if r["V"] <= vmax])
            current, fixed = rank(s, vmax), rank(s, vmax, final)
            self.assertEqual(fixed["feasible"], "A|B")
            if previous:
                nested(previous, s)
                self.assertEqual(current, fixed)
            else:
                self.assertEqual(current["feasible"], "A|B|C")
            previous = s

    def test_drift_diagnostic(self):
        rows = [observation("A", 1, 0, 10, 10), observation("B", 1, 0, 11, 11)]
        rows[0]["p0"]["P"] = 10.6
        r = grids((scores(rows), scores(rows, "p0")), 1)
        self.assertTrue(r["P_stable"])
        self.assertFalse(r["P_separated"])
        self.assertTrue(r["Q_separated"])
        rows[0]["p0"]["P"] = 12
        r = grids((scores(rows), scores(rows, "p0")), 1)
        self.assertFalse(r["P_stable"])

    def test_output_requires_empty_directory(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "data.csv"
            path.write_text("untouched")
            with self.assertRaises(ValueError):
                export(path.parent)
            self.assertEqual(path.read_text(), "untouched")
