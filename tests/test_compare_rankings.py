import json
import sys
import tempfile
import unittest
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compare_rankings import paired_interval, read_scores


class PairedRankingsTest(unittest.TestCase):
    def test_example_counts_and_mean_difference(self):
        pairs = read_scores(ROOT / "examples" / "paired_rankings.jsonl", 3)
        changes = [candidate - baseline for baseline, candidate in pairs]
        self.assertEqual((sum(d > 0 for d in changes), sum(d < 0 for d in changes)), (2, 3))
        self.assertEqual(changes.count(0), 3)
        self.assertAlmostEqual(fmean(changes), -0.0625)

    def test_bootstrap_keeps_query_pairs_together(self):
        # Identical methods can have variable scores across queries, but zero paired uncertainty.
        scores = [0, 0.5, 1.0]
        changes = [candidate - baseline for baseline, candidate in zip(scores, scores)]
        self.assertEqual(paired_interval(changes, 100, 3), (0.0, 0.0))
        self.assertEqual(paired_interval([-0.5, 0.5], 100, 3), (-0.5, 0.5))
        self.assertEqual(paired_interval([0.5], 100, 3), (0.5, 0.5))
        with self.assertRaises(ValueError):
            paired_interval(changes, 1, 3)

    def test_rejects_ambiguous_or_incomplete_query_rows(self):
        base = dict(query_id="q1", relevant_ids=["d1"], baseline_ids=[], candidate_ids=["d1"])
        cases = [
            ([base, base], "duplicate query_id"),
            ([dict(base, query_id="")], "nonempty query_id"),
            ([dict(base, candidate_ids=["x", "x"])], "duplicate document"),
            ([dict(base, relevant_ids=[])], "labeled document"),
            ([{key: val for key, val in base.items() if key != "candidate_ids"}], "candidate_ids"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "records.jsonl"
            for rows, error in cases:
                with self.subTest(error=error):
                    path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, error):
                        read_scores(path, 1)
            path.write_text(json.dumps(base), encoding="utf-8")
            self.assertEqual(read_scores(path, 1), [(0.0, 1.0)])
            with self.assertRaises(ValueError):
                read_scores(path, 0)


if __name__ == "__main__":
    unittest.main()
