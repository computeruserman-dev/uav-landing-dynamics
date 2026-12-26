"""A release, a smaller episode maximum and a different minimizer are separate events."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from episodes import decision


def trajectory(q, e, p, returns=0):
    return dict(Q=q, P1=e, P=p, returns=returns, s_min_mm=-20, s_max_mm=25,
                R_min=0, leg_mm=20)


class EpisodeCoverage(unittest.TestCase):
    def setUp(self):
        self.group = {"A": [trajectory(3, 8, 8)]*24, "B": [trajectory(4, 5, 5)]*24}
        self.expected = dict(feasible="A|B", Q="A", E="B", P="B")

    def test_no_release_uses_all_records(self):
        self.group["Z"] = [trajectory(2, 3, 201, 1)]*24
        row = decision(self.group, "", self.expected)
        self.assertEqual((row["coverage"], row["records"], row["recovered"]), ("none", 48, 1))

    def test_released_record_can_leave_maximum_unchanged(self):
        self.group["A"][0] = trajectory(3, 4, 6, 1)
        row = decision(self.group, "", self.expected)
        self.assertEqual((row["coverage"], row["unequal_records"], row["unequal_maxima"]),
                         ("some", 1, 0))

    def test_only_governing_release_changes_code(self):
        self.group["B"][0] = trajectory(4, 5, 10, 1)
        self.expected["P"] = "A"
        row = decision(self.group, "", self.expected)
        self.assertEqual((row["coverage"], row["unequal_maxima"], row["change_E"]), ("some", 1, 1))

    def test_release_can_affect_every_mount_without_changing_choice(self):
        self.group = {"A": [trajectory(3, 8, 10, 1)]*24, "B": [trajectory(4, 5, 9, 1)]*24}
        row = decision(self.group, "", self.expected)
        self.assertEqual((row["coverage"], row["unequal_maxima"], row["change_E"]), ("all", 2, 0))


if __name__ == "__main__":
    unittest.main()
