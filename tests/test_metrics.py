import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rag_eval import (  # noqa: E402
    hit_at_k,
    mean_reciprocal_rank_at_k,
    reciprocal_rank_at_k,
    two_sided_sign_test_p_value,
)


class RetrievalMetricsTest(unittest.TestCase):
    def test_hit_at_k(self) -> None:
        self.assertEqual(hit_at_k(["a", "b", "c"], {"c"}, 2), 0.0)
        self.assertEqual(hit_at_k(["a", "b", "c"], {"c"}, 3), 1.0)

    def test_reciprocal_rank_at_k(self) -> None:
        self.assertEqual(reciprocal_rank_at_k(["a", "b", "c"], {"b"}, 3), 0.5)
        self.assertEqual(reciprocal_rank_at_k(["a", "b", "c"], {"c"}, 2), 0.0)

    def test_mean_reciprocal_rank(self) -> None:
        score = mean_reciprocal_rank_at_k(
            [["a", "b"], ["c", "d"]], [{"a"}, {"d"}], 2
        )
        self.assertEqual(score, 0.75)

    def test_invalid_k(self) -> None:
        with self.assertRaises(ValueError):
            hit_at_k(["a"], {"a"}, 0)

    def test_sign_test_matches_case_study(self) -> None:
        self.assertAlmostEqual(two_sided_sign_test_p_value(56, 33), 0.01919, places=4)

    def test_sign_test_edge_cases(self) -> None:
        self.assertEqual(two_sided_sign_test_p_value(0, 0), 1.0)
        self.assertEqual(two_sided_sign_test_p_value(1, 1), 1.0)
        with self.assertRaises(ValueError):
            two_sided_sign_test_p_value(-1, 2)


if __name__ == "__main__":
    unittest.main()
