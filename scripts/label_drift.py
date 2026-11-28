#!/usr/bin/env python3
"""Replay one set of synthetic rankings before and after a catalog reorder."""

import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rag_eval import hit_at_k, mean_reciprocal_rank_at_k


class Case(NamedTuple):
    question: str
    source_id: str
    ranking: tuple[str, ...]


ORIGINAL_ORDER = ("device-loans", "study-rooms", "book-renewals", "quiet-hours")
REBUILT_ORDER = ("study-rooms", "book-renewals", "device-loans", "quiet-hours")
CASES = (
    Case("May I borrow a laptop?", "device-loans", ("device-loans", "study-rooms", "book-renewals")),
    Case("Can I reserve a room?", "study-rooms", ("quiet-hours", "study-rooms", "device-loans")),
    Case("Can I keep my book longer?", "book-renewals", ("book-renewals", "quiet-hours", "study-rooms")),
    Case("When must I keep quiet?", "quiet-hours", ("quiet-hours", "study-rooms", "device-loans")),
)


def replay_row_labels(original_order, rebuilt_order, source_ids):
    """Resolve old row numbers against a rebuilt catalog containing the same sources."""
    positions = {source_id: row for row, source_id in enumerate(original_order)}
    if len(positions) != len(original_order) or sorted(original_order) != sorted(rebuilt_order):
        raise ValueError("This example requires two orderings of the same unique source IDs.")
    return [rebuilt_order[positions[source_id]] for source_id in source_ids]


def score(rankings, labels):
    relevance = [{source_id} for source_id in labels]
    mrr = mean_reciprocal_rank_at_k(rankings, relevance, 3)
    hits = sum(hit_at_k(ranking, gold, 1) for ranking, gold in zip(rankings, relevance))
    return int(hits), mrr


def main():
    rankings = [case.ranking for case in CASES]
    stable = [case.source_id for case in CASES]
    before = replay_row_labels(ORIGINAL_ORDER, ORIGINAL_ORDER, stable)
    stale = replay_row_labels(ORIGINAL_ORDER, REBUILT_ORDER, stable)

    print("Synthetic library catalog. All three evaluations use the same four rankings.")
    print(f"{'Question':30} {'Correct source':15} Source at the old row after reorder")
    for case, source_at_old_row in zip(CASES, stale):
        print(f"{case.question:30} {case.source_id:15} {source_at_old_row}")
    print()
    for description, labels in (
        ("Original catalog, row labels", before),
        ("Reordered catalog, old row labels", stale),
        ("Reordered catalog, stable IDs", stable),
    ):
        hits, mrr = score(rankings, labels)
        print(f"{description:35} Hit@1 {hits}/{len(rankings)}   MRR@3 {mrr:.3f}")


if __name__ == "__main__":
    main()
