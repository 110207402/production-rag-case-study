#!/usr/bin/env python3
"""Evaluate synthetic JSONL retrieval results with no external dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rag_eval import hit_at_k, mean_reciprocal_rank_at_k  # noqa: E402


def load_records(path: Path) -> list[dict[str, object]]:
    records = []
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSON on line {line_number}") from exc
    return records


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 scripts/evaluate.py PATH.jsonl")

    records = load_records(Path(sys.argv[1]))
    rankings = [record["ranked_ids"] for record in records]
    relevance = [record["relevant_ids"] for record in records]

    for k in (1, 3, 5):
        hits = [
            hit_at_k(ranking, relevant, k)
            for ranking, relevant in zip(rankings, relevance)
        ]
        hit_rate = sum(hits) / len(hits) if hits else 0.0
        mrr = mean_reciprocal_rank_at_k(rankings, relevance, k)
        print(f"Hit@{k}: {hit_rate:.3f} | MRR@{k}: {mrr:.3f}")


if __name__ == "__main__":
    main()
