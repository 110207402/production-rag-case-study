# Production RAG: From Retrieval Experiments to a Shared Pipeline

An anonymized engineering case study of a legal-domain Retrieval-Augmented Generation (RAG) system that moved from a zero-to-one prototype into production, then became the foundation of a shared advanced RAG pipeline.

> **Public-sanitized portfolio:** This repository contains an original retrospective and generic evaluation utilities only. It does **not** contain employer source code, documents, prompts, credentials, endpoints, or proprietary data. All examples are synthetic.

## At a glance

- **Role:** Primary architect and implementer; designed the end-to-end pipeline and personally completed approximately 90% of the production implementation.
- **Scope:** 64,067 chunks across five heterogeneous knowledge sources.
- **Deployment:** Shipped as an agent on an internal AI platform and merged into the platform's shared RAG foundation.
- **Internal 100-query benchmark:** 86% document Hit@20, 89% document Hit@50, and 78% strict article Recall@50.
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
- HyDE-based query expansion and multiple retrieval routes;
- reciprocal-rank fusion with source-aware candidate handling;
- evidence-grounded answers with direct reference links;
- a registry/adapter design so domain-specific behavior could be injected into a reusable engine.

The answer stage deliberately remained a single agent. An early multi-agent design—with separate confidence, evidence, answer, and grounding agents—was simplified after considering API cost, latency, maintainability, and platform fit.

## Evaluation

The compliance team initially supplied 24 realistic questions and ideal answers, but not passage-level ground truth. A broader internal benchmark was therefore built from the same question style and labeled at document/article level. The principal production-facing results were:

| Evaluation | Result |
|---|---:|
| Document Hit@20 | 86% |
| Document Hit@50 | 89% |
| Strict article Recall@50 | 78% |
| Answer-model blind A/B | 56 wins / 33 losses / 11 ties |
| Two-sided sign-test p-value | 0.019 |

These are internal benchmark results, not claims of performance on all legal questions. The evaluation methodology and its limitations are described in [docs/evaluation.md](docs/evaluation.md).

## Decisions shaped by evidence

### 1. Removed a paid reranker

A separate 100-query evaluation showed that a paid Cohere reranker reduced Hit@1 from 34 to 26 and MRR from 0.467 to 0.416. It was removed, improving cost and simplifying the pipeline instead of preserving a fashionable component that did not help this workload.

### 2. Rejected GraphRAG after a full-scale experiment

The graph experiment extracted roughly 860,000 mentions, 230,000 entities, and 10.8 million edges. The improvement remained within the noise range, so it was not shipped. Scale of implementation was not treated as evidence of value.

### 3. Migrated lexical search out of the application process

An in-process BM25 index appeared fast and memory-efficient in a long-lived offline process. In a containerized, multi-worker environment, however, cold starts repeatedly rebuilt the index and duplicated memory. After trying warm-up, locks, background construction, and persistence, lexical retrieval was moved to a persistent database search index. This eliminated the entire cold-start failure mode.

### 4. Repaired the ruler before tuning the system

A regenerated sampling file changed chunk order while labels still referred to positional indices. This silently misaligned 83 of 150 ground-truth references (55.3%). Fixing labels—without changing the model, embeddings, or index—moved R@10 from 0.773 to 0.925 and MRR@10 from 0.624 to 0.847.

The incident changed the team's optimization order: validate benchmark lineage and inspect failures first; only then tune retrieval. See [docs/evaluation.md](docs/evaluation.md).

## Leadership reflection

Three interns initially contributed to preprocessing, GraphRAG research, chunking, and benchmark construction. When intermediate deliverables did not meet the production bar, I rewrote most components under a tight deadline. That protected delivery, but it also revealed a management weakness: I had allowed review cycles to become too long and then over-absorbed the work.

If leading the project again, I would use a short daily alignment, review high-risk deliverables together at intermediate checkpoints, and distinguish clearly between a learning task and a production-critical dependency. The strongest team contribution—jointly constructing and reviewing the evaluation set—also showed where collaboration created more value than parallel implementation.

## What this repository includes

- generic, dependency-free retrieval metrics;
- a two-sided sign-test implementation for paired win/loss evaluations;
- synthetic examples and unit tests;
- architectural and evaluation lessons suitable for public discussion.

It intentionally excludes the original application, corpus, prompts, platform adapters, deployment configuration, and company-specific implementation.

## Run the public example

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
