"""Transparent metrics used in the public synthetic evaluation example."""

from __future__ import annotations

from math import comb
from typing import Hashable, Iterable, Sequence


def _validate_k(k: int) -> None:
    if k < 1:
        raise ValueError("k must be at least 1")


def hit_at_k(
    ranked_ids: Sequence[Hashable], relevant_ids: Iterable[Hashable], k: int
) -> float:
    """Return 1.0 when a relevant item occurs in the first k results."""

    _validate_k(k)
    relevant = set(relevant_ids)
    if not relevant:
        return 0.0
    return float(any(item in relevant for item in ranked_ids[:k]))


def reciprocal_rank_at_k(
    ranked_ids: Sequence[Hashable], relevant_ids: Iterable[Hashable], k: int
) -> float:
    """Return the reciprocal rank of the first relevant result, capped at k."""

    _validate_k(k)
    relevant = set(relevant_ids)
    for rank, item in enumerate(ranked_ids[:k], start=1):
        if item in relevant:
            return 1.0 / rank
    return 0.0


def mean_reciprocal_rank_at_k(
    rankings: Sequence[Sequence[Hashable]],
    relevance_sets: Sequence[Iterable[Hashable]],
    k: int,
) -> float:
    """Compute mean reciprocal rank for aligned rankings and relevance sets."""

    _validate_k(k)
    if len(rankings) != len(relevance_sets):
        raise ValueError("rankings and relevance_sets must have the same length")
    if not rankings:
        return 0.0
    scores = [
        reciprocal_rank_at_k(ranking, relevant, k)
        for ranking, relevant in zip(rankings, relevance_sets)
    ]
    return sum(scores) / len(scores)


def two_sided_sign_test_p_value(wins: int, losses: int) -> float:
    """Exact two-sided sign-test p-value; ties should be excluded by the caller."""

    if wins < 0 or losses < 0:
        raise ValueError("wins and losses must be non-negative")
    n = wins + losses
    if n == 0:
        return 1.0

    tail_end = min(wins, losses)
    one_sided_tail = sum(comb(n, i) for i in range(tail_end + 1)) / (2**n)
    return min(1.0, 2.0 * one_sided_tail)
