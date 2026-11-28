# Production RAG: From Retrieval Experiments to a Shared Pipeline

An anonymized engineering case study of a legal-domain Retrieval-Augmented Generation (RAG) system that moved from a zero-to-one prototype into production, then became the foundation of a shared advanced RAG pipeline.

> **Public-sanitized portfolio:** This repository contains an original retrospective and generic evaluation utilities only. It does **not** contain employer source code, documents, prompts, credentials, endpoints, or proprietary data. All examples are synthetic.

**Start here:** [Why we dropped the reranker](#1-removed-a-paid-reranker) · [How we found a broken benchmark](#4-repaired-the-ruler-before-tuning-the-system) · [Run the two worked examples](#run-the-public-example)

[More projects by Hao-Hsuan (Danny) Chen](https://github.com/110207402), including speech evaluation, portfolio backtesting and rainfall forecasting.

## At a glance

- **Role:** Led a four-person intern team. Designed the architecture and built the retrieval, answer-generation and evaluation components.
- **Scope:** 64,067 chunks across five heterogeneous knowledge sources.
- **Deployment:** Shipped as an agent on an internal AI platform and merged into the platform's shared RAG foundation.
- **Retrieval:** On the same 100 questions and relevance labels, a correct source appeared in the top 20 for 77 questions with dense search alone and 92 with hybrid search.
- **Answer-model blind A/B:** The shipped model won 56, lost 33, and tied 11 against the prior model (`p = 0.019`, two-sided sign test).
- **Engineering principle:** Optimize the whole system—evaluation quality, retrieval, latency, cost, and production reliability—not a leaderboard metric in isolation.

## The problem

Compliance specialists needed to compare internal policies with a large body of external regulations. A prior search-based chatbot produced ordinary results, while the new project began with a business requirement but no inherited pipeline or reliable retrieval benchmark.

The hardest part was not generating fluent answers. It was retrieving the correct legal evidence, proving the improvement with imperfect labels, and ensuring that a research-quality pipeline would survive a containerized production environment.

## System design

```mermaid
flowchart LR
    A["Heterogeneous knowledge sources"] --> B["Structure-aware ingestion and chunking"]
    Q["User query"] --> H["Query expansion / HyDE"]
    B --> D["Dense retrieval"]
    B --> S["Persistent lexical search"]
    H --> D
    H --> S
    D --> F["Rank fusion and source-aware selection"]
    S --> F
    F --> E["Evidence-grounded answer generation"]
    E --> V["Citations and reference links"]
    M["Versioned evaluation harness"] -.-> B
    M -.-> F
    M -.-> E
```

The final architecture combined:

- structure-aware chunking for legal articles and policy documents;
- dense and BM25-style lexical retrieval;
- HyDE-based query expansion with more weight on the employee's original terms in lexical search;
- reciprocal-rank fusion with source-aware candidate handling;
- evidence-grounded answers with direct reference links;
- a registry/adapter design so domain-specific behavior could be injected into a reusable engine.

The answer stage deliberately remained a single agent. An early multi-agent design—with separate confidence, evidence, answer, and grounding agents—was simplified after considering API cost, latency, maintainability, and platform fit.

## Evaluation

The compliance team supplied 24 questions and expected answers. The internal benchmark expanded these to 100 questions using the same question style. We rescored saved rankings from both retrieval methods against the same revised relevance labels. A document hit means that at least one of the first 20 passages came from a relevant source.

| Evaluation | Result |
|---|---:|
| Document Hit@20, dense search alone | 77/100 |
| Document Hit@20, hybrid search | 92/100 |
| Answer-model blind A/B | 56 wins / 33 losses / 11 ties |
| Two-sided sign-test p-value | 0.019 |

The blind A/B compared answer models in a separate test. The public example uses synthetic data. For details on the relevance labels and the earlier 86% figure, see [the evaluation notes](docs/evaluation.md).

## Decisions shaped by evidence

### 1. Removed a paid reranker

In a separate 100-query comparison, the paid reranker reduced first-position hits from 34 to 26 and mean reciprocal rank at 30 from 0.467 to 0.416. Across 10,000 paired bootstrap resamples we found no reliable gain, so we left it out of production.

### 2. Rejected GraphRAG after a full-scale experiment

The graph experiment extracted roughly 860,000 mentions, 230,000 entities, and 10.8 million edges. The improvement remained within the noise range, so it was not shipped. Scale of implementation was not treated as evidence of value.

### 3. Migrated lexical search out of the application process

An in-process BM25 index appeared fast and memory-efficient in a long-lived offline process. In a containerized, multi-worker environment, however, cold starts repeatedly rebuilt the index and duplicated memory. After trying warm-up, locks, background construction, and persistence, lexical retrieval was moved to a persistent database search index. This eliminated the entire cold-start failure mode.

### 4. Repaired the ruler before tuning the system

A regenerated sampling file changed chunk order while labels still referred to positional indices. This silently misaligned 83 of 150 ground-truth references (55.3%). Fixing labels—without changing the model, embeddings, or index—moved R@10 from 0.773 to 0.925 and MRR@10 from 0.624 to 0.847.

The incident changed the team's optimization order: validate benchmark lineage and inspect failures first; only then tune retrieval. See [docs/evaluation.md](docs/evaluation.md).

## Leadership reflection

I taught my teammates how the retrieval pipeline worked and divided the research and implementation tasks among us. Teammates prepared documents, helped construct the benchmark and investigated reranking. Comparing candidates on the same questions gave us a way to decide together which components earned their place in production.

## What this repository includes

- generic, dependency-free retrieval metrics;
- a two-sided sign-test implementation for paired win/loss evaluations;
- synthetic examples and unit tests;
- architectural and evaluation lessons suitable for public discussion.

It intentionally excludes the original application, corpus, prompts, platform adapters, deployment configuration, and company-specific implementation.

## Run the public example

Two small experiments let you inspect the evaluation logic using fictional queries. Both run locally with Python’s standard library.

**When a benchmark changes under your feet.** The library search returns the same four rankings in every run. Reordering the catalog makes the apparent first-place hits fall from 3/4 to 1/4. Switching from row numbers to stable source IDs restores the original score. [Read the example](scripts/label_drift.py)

```bash
python3 scripts/label_drift.py
```

**When a reranker helps some searches and hurts others.** In the eight-query fixture, the candidate improves the first relevant result twice, pushes it down three times and ties three times at a cutoff of three. The mean change in reciprocal rank is −0.0625. Its 95% paired bootstrap interval spans zero. Edit a candidate ranking in the fixture and run the comparison again to see how much one query changes the result. [Inspect the eight query pairs](examples/paired_rankings.jsonl) · [Read the scoring code](scripts/compare_rankings.py)

```bash
python3 scripts/compare_rankings.py examples/paired_rankings.jsonl
```

To run the test suite and the original scoring example:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/evaluate.py examples/synthetic_evaluation.jsonl
```

## Repository map

```text
.
├── docs/
│   ├── decisions.md
│   └── evaluation.md
├── examples/synthetic_evaluation.jsonl
├── scripts/evaluate.py
├── src/rag_eval/metrics.py
└── tests/test_metrics.py
```

## License and security

Code in this public retrospective is available under the MIT License. Please see [SECURITY.md](SECURITY.md) before reporting a concern.
