#!/usr/bin/env python3
"""Compare rankings on the same labeled queries using a paired query bootstrap."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from statistics import fmean, quantiles

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rag_eval import reciprocal_rank_at_k


def valid_id(value: object) -> bool:
    return isinstance(value, str) and bool(value) and value == value.strip()


def read_scores(path: Path, k: int) -> list[tuple[float, float]]:
    """Score each query once. An empty ranking is a miss at every cutoff."""
    if k < 1:
        raise ValueError("k must be at least 1")
    seen = set()
    pairs = []
    with path.open(encoding="utf-8") as rows:
        for line_no, line in enumerate(rows, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"line {line_no}: invalid JSON") from error
            if not isinstance(row, dict) or not valid_id(row.get("query_id")):
                raise ValueError(f"line {line_no}: expected a nonempty query_id")
            query_id = row["query_id"]
            if query_id in seen:
                raise ValueError(f"line {line_no}: duplicate query_id {query_id!r}")
            seen.add(query_id)
            for key in ("relevant_ids", "baseline_ids", "candidate_ids"):
                ids = row.get(key)
                if not isinstance(ids, list) or not all(valid_id(item) for item in ids):
                    raise ValueError(f"line {line_no}: {key} must be a list of document IDs")
                if len(ids) != len(set(ids)):
                    raise ValueError(f"line {line_no}: duplicate document ID in {key}")
            gold = row["relevant_ids"]
            if not gold:
                raise ValueError(f"line {line_no}: relevant_ids must contain a labeled document")
            baseline = reciprocal_rank_at_k(row["baseline_ids"], gold, k)
            candidate = reciprocal_rank_at_k(row["candidate_ids"], gold, k)
            pairs.append((baseline, candidate))
    if not pairs:
        raise ValueError("expected at least one labeled query")
    return pairs


def paired_interval(differences: list[float], resamples: int, seed: int) -> tuple[float, float]:
    """95% percentile interval for the mean of query-level candidate-minus-baseline differences."""
    if not differences:
        raise ValueError("expected at least one paired difference")
    if resamples < 2:
        raise ValueError("resamples must be at least 2")
    rng = random.Random(seed)
    means = [fmean(rng.choices(differences, k=len(differences))) for _ in range(resamples)]
    cutpoints = quantiles(means, n=40, method="inclusive")
    return cutpoints[0], cutpoints[-1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--k", type=int, default=3, help="reciprocal rank cutoff (default: 3)")
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        pairs = read_scores(args.input, args.k)
        differences = [candidate - baseline for baseline, candidate in pairs]
        lower, upper = paired_interval(differences, args.resamples, args.seed)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    up = sum(d > 0 for d in differences)
    down = sum(d < 0 for d in differences)
    tied = len(pairs) - up - down
    print(f"Queries: {len(pairs)} | First relevant result at k={args.k}: {up} up, {down} down, {tied} tied")
    print(f"Baseline MRR@{args.k}: {fmean(baseline for baseline, _ in pairs):.4f}")
    print(f"Candidate MRR@{args.k}: {fmean(candidate for _, candidate in pairs):.4f}")
    print(f"Difference (candidate - baseline): {fmean(differences):+.4f}")
    print(f"95% paired bootstrap interval: [{lower:+.4f}, {upper:+.4f}] "
          f"({args.resamples:,} resamples, seed {args.seed})")


if __name__ == "__main__":
    main()
