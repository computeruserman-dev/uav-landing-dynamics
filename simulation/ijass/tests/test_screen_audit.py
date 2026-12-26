"""Check each inclusive historical limit and the signs of travel and reaction."""
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from screen_audit import passed, verify


class ScreenTests(unittest.TestCase):
    def test_boundaries(self):
        limits = (200., 20., -20., 25., 0.)
        self.assertTrue(all(passed(limits)))
        for i, direction in enumerate((1., 1., -1., 1., -1.)):
            case = list(limits)
            case[i] = math.nextafter(case[i], direction * math.inf)
            with self.subTest(i=i):
                self.assertEqual(passed(case), tuple(j != i for j in range(5)))

    def test_guide_only_failure(self):
        # Linear mixed_0005, C20D10. Rounded extrema are well away from the thresholds.
        self.assertEqual(passed((173.247, 16.026, -6.751, 17.628, -4.419)),
                         (True, True, True, True, False))

    def test_malformed_input(self):
        for values in ((math.nan, 1., 0., 10., 2.), (130., 15., 10., -5., 1.)):
            with self.assertRaises(ValueError):
                passed(values)
        with self.assertRaises(ValueError):
            verify(Path("."), b"wrong archive")


if __name__ == "__main__":
    unittest.main()
