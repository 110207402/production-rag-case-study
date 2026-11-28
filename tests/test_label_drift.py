import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from label_drift import CASES, ORIGINAL_ORDER, REBUILT_ORDER, replay_row_labels, score


class LabelDriftTest(unittest.TestCase):
    def test_reorder_changes_gold_resolved_by_row(self):
        labels = [case.source_id for case in CASES]
        before = replay_row_labels(ORIGINAL_ORDER, ORIGINAL_ORDER, labels)
        stale = replay_row_labels(ORIGINAL_ORDER, REBUILT_ORDER, labels)
        self.assertEqual(before, labels)
        self.assertEqual(stale, ["study-rooms", "book-renewals", "device-loans", "quiet-hours"])
        rankings = [case.ranking for case in CASES]
        self.assertEqual(score(rankings, stale), (1, 0.375))
        self.assertEqual(score(rankings, labels), (3, 0.875))

    def test_changed_catalog_is_not_a_reorder(self):
        for changed in [("a", "b", "a"), ("a", "c"), ("a",)]:
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                replay_row_labels(("a", "b"), changed, ["a"])


if __name__ == "__main__":
    unittest.main()
