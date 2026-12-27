"""A smaller worst load need not imply an advantage at each angle."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase_pairs import compare


class PhasePairsTest(unittest.TestCase):
    def test_two_of_three_against_minimax(self):
        x = compare({5: 22., 10: 23., 20: 32.}, {20: 24., 10: 27., 5: 25.})
        self.assertEqual((x["negative"], x["ties"], x["n"]), (2, 0, 3))
        self.assertEqual((x["min_N"], x["min_at_deg"]), (-4., 10))
        self.assertEqual(x["maxima_diff_N"], 5.)

    def test_same_mount(self):
        x = compare({30: 34., 15: 19.}, {15: 19., 30: 34.})
        self.assertEqual((x["negative"], x["ties"], x["min_at_deg"]), (0, 2, 15))
        self.assertEqual(x["maxima_diff_N"], 0.)

    def test_mismatched_sets(self):
        for a, b in [({}, {}), ({5: 1.}, {10: 1.})]:
            with self.assertRaises(ValueError):
                compare(a, b)


if __name__ == "__main__":
    unittest.main()
