"""Exercise geometric separation and the selected-case reduction of H077."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cases import geometry, mask, separated, spring_maximum, table


class GeometricEvents(unittest.TestCase):
    def test_joint_clearance_and_time(self):
        self.assertEqual(mask(-.1, -.1), 15)
        self.assertEqual(mask(-.1, .1), 9)
        self.assertEqual(mask(.1, -.1), 6)
        self.assertEqual(mask(.1, .1), 0)
        self.assertFalse(separated(1e-8, .1))
        self.assertFalse(separated(.1, 1e-8))
        self.assertTrue(separated(1.01e-8, 1.01e-8))

    def test_zero_force_and_partial_contact(self):
        # A clamped, compressed foot still belongs to the geometric episode.
        samples = [(0, -1, -1), (.1, -1, 1), (.2, 1, 1), (.3, 2, 3), (.4, 1, -1)]
        events = [[t, i, j, t, t] for t, i, j in
                  [(0, 0, 15), (.1, 15, 9), (.2, 9, 0), (.4, 0, 6)]]
        result = dict(events=events, P_s=.42, peak_episode=2, returns=1, release_s=.2,
                      s_max_mm=0, R_min=0, end_s=.42)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "nodes.csv"
            with path.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow("t F d mask T v vp s R g1 g2 q1 q2 N1 N2".split())
                for t, g1, g2 in samples:
                    w.writerow([t, 0, 0, mask(g1, g2), 0, 0, 0, 0, 0, g1, g2, 0, 0, 0, 0])
                w.writerow([.42, 4, 0, 6, 0, 0, 0, 0, 0, 1, -1, 0, 0, 0, 2])
            rows, _, _, first = geometry(path, Path(tmp) / "slice.csv", result)
        self.assertEqual([r["kind"] for r in rows], ["touch", "subset", "release", "return"])
        self.assertEqual(rows[2]["max_common_gap_m"], 2)
        self.assertEqual(first, .4)

    def test_between_node_peak(self):
        # s = 2 - (t - 0.25)^2 metres on the unit interval.
        a = dict(t_s=0, s_mm=1937.5, sd=.5)
        b = dict(t_s=1, s_mm=1437.5, sd=-1.5)
        t, e = spring_maximum(a, b, 3)
        self.assertAlmostEqual(t, .25)
        self.assertAlmostEqual(e, 6)


class CaseComparison(unittest.TestCase):
    def test_selected_arrivals_and_fixed_mount(self):
        root = Path(__file__).resolve().parents[3] / "data/mount_selection_loss"
        by_phase = list(table(root / "rail_case_phase.csv"))
        fixed = list(table(root / "rail_case_mounts.csv"))
        for filename, expected in (("arrival_loss.csv", 72), ("fixed_phase_selection.csv", 3)):
            subset = [r for r in table(root / filename)
                      if r["base"] == "rail_pitch" and float(r["V"]) == .3 and float(r["ms"]) == 80]
            self.assertEqual(len(subset), expected)
            for decision in subset:
                if "phase" in decision:
                    group = [r for r in by_phase if float(r["phase"]) == float(decision["phase"])]
                    winner = "j_"
                else:
                    group = fixed
                    winner = "J_"
                self.assertEqual(len(group), 12)
                for r in group:
                    for k in ("Q", "P"):
                        self.assertEqual(r[winner+k], decision["j_"+k])
                    for k in ("delta_Q_N", "loss_N", "loss_pct", "saving_pct"):
                        self.assertAlmostEqual(float(r[k]), float(decision[k]), places=11)
                    for flag, field in (("near_Q_005", "bp50_Q"), ("near_Q_01", "bp100_Q")):
                        self.assertEqual(r[flag] == "True", r["mount"] in decision[field].split("|"))


if __name__ == "__main__":
    unittest.main()
