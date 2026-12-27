"""Small, constructed examples distinguish screening, ranking, validation and censoring."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from decisions import DESIGNS, LEVELS, choice, transfer
from records import first_peaks
from reaction import contrast


def fixture(q, e, p):
    m = dict(status="complete", all_depths=1, P_pair="example")
    for prefix in LEVELS:
        for name, v in dict(Q=q, E=e, P=p, Q10=q, Q50=q, Q100=q,
                             leg_mm=20, s_min_mm=-20, s_max_mm=25, R_min=0).items():
            m[prefix + name] = v
    return m


def options():
    d = {k: fixture(20, 40, 100) for k in DESIGNS}
    d[DESIGNS[0]] = fixture(5, 15, 18)
    d[DESIGNS[1]] = fixture(8, 8, 22)
    d[DESIGNS[2]] = fixture(10, 10, 10)
    return d


class Decisions(unittest.TestCase):
    def test_distinct_minimizers(self):
        r = choice(options())
        self.assertEqual([r[k] for k in "QEP"], DESIGNS[:3])
        self.assertEqual((r["loss_Q"], r["loss_E"]), (8, 12))
        self.assertEqual(r["n"], 12)

    def test_unknown_withholds_decision(self):
        d = options()
        d[DESIGNS[-1]]["status"] = "unresolved"
        self.assertEqual(choice(d), {"status": "unresolved"})

    def test_stops_and_time_levels(self):
        d = options()
        d[DESIGNS[0]]["status"] = "stop"
        self.assertEqual(choice(d)["Q"], DESIGNS[1])
        d[DESIGNS[2]]["prev_R_min"] = -.1
        self.assertEqual(choice(d)["status"], "screen_shift")
        d[DESIGNS[2]]["R_min"] = -.1
        self.assertEqual(choice(d)["P"], DESIGNS[1])
        self.assertEqual(choice(d, down=24.9)["status"], "empty")

    def test_exact_tie(self):
        d = options()
        d[DESIGNS[1]] = d[DESIGNS[0]].copy()
        a = choice(d)
        self.assertEqual(a["Q"], DESIGNS[0])
        self.assertEqual(a["gap_Q"], 0)
        self.assertFalse(a["stable_Q"])

    def test_negative_transfer_and_disqualification(self):
        d, e = options(), options()
        e[DESIGNS[0]] = fixture(2, 4, 6)
        result = transfer(choice(d), choice(e), d, e)
        self.assertEqual(result["Q_signed"], -4)
        e[DESIGNS[0]] = fixture(2, 4, 210)
        result = transfer(choice(d), choice(e), d, e)
        self.assertEqual(result["Q_ok"], 0)
        self.assertNotIn("Q_signed", result)

    def test_reaction_cap_uses_separate_peaks(self):
        d = options()
        d[DESIGNS[1]] = fixture(7, 12, 13)
        for m in d.values():
            m["R_max"] = 55
        d[DESIGNS[2]]["R_max"] = 60
        row = contrast(choice(d), d, "")
        self.assertEqual((row["alt"], row["gain"], row["uncapped"]), (DESIGNS[1], 5, 8))
        self.assertEqual(row["cap_margin"], 0)
        d[DESIGNS[2]]["R_max"] = 50
        row = contrast(choice(d), d, "")
        self.assertEqual((row["alt"], row["gain"]), (DESIGNS[2], 8))

    def test_shallow_dip_and_full_release(self):
        # episode, cycle, start, end, force, time, crest, time, trough, closure
        seq = [[1, 1, 0, 1, 4, .2, .18, .3, .159, 1],
               [1, 2, 1, 2, 5, 1.2, .2, 1.3, 0., 2],
               [2, 1, 3, 4, 9, 3.1, .3, 3.4, .21, 0]]
        peaks, flag = first_peaks(dict(cycles=seq, Q=4, P1=5, P=9))
        self.assertEqual(peaks, {"Q10": 4, "Q50": 5, "Q100": 5})
        self.assertTrue(all(flag.values()))
        seq[1][-1] = 0
        _, flag = first_peaks(dict(cycles=seq[:2], Q=4, P1=5, P=5))
        self.assertEqual(flag, {10: True, 50: False, 100: False})


if __name__ == "__main__":
    unittest.main()
