# Evaluation design and lessons

## Why the benchmark was difficult

The initial business evaluation contained realistic legal questions and ideal responses, but no explicit mapping to the source documents or articles that should be cited. That made answer-level judgment possible while leaving retrieval failures difficult to diagnose.

The team expanded coverage with an internal query set modeled on the original questions, then labeled the supporting sources. Generating questions directly from individual chunks would have produced clean labels but unrealistically easy retrieval tasks, so the benchmark favored natural question style over automatic label certainty.

## Metric hierarchy

The system tracked several levels rather than optimizing a single number:

1. **Document Hit@k:** Does at least one relevant document appear in the first `k` results?
2. **Article Recall@k:** Are the strict supporting legal articles represented among the candidates?
3. **Ranking quality:** How early does the first relevant item appear?
4. **Answer quality:** Does the response answer the question and remain grounded in retrieved evidence?
5. **Operational quality:** Are cost, latency, cold-start behavior, and citation links acceptable in production?

A routing experiment improved retrieval metrics without improving end-to-end answers. It was not shipped, illustrating why offline retrieval gains are necessary but not always sufficient.

## Comparing retrieval methods on 100 questions

We used the same 100 questions, corpus mapping and revised relevance labels to rescore saved rankings. The first 20 passages included at least one relevant source document on 77 questions with dense retrieval alone and 92 with three-route hybrid retrieval. This measures source retrieval. We evaluated the generated answers separately.

An earlier report used pooled relevance labels and recorded 86% document Hit@20, 89% document Hit@50 and 78% strict article Recall@50. The label sets differ. The matched comparison above is the basis for the 15 percentage-point gain.

## Label alignment in a separate 150-query study

Labels were once linked to chunks through positional helper indices. When the sampled-chunk file was regenerated, order changed while the labels did not. The benchmark still ran and produced plausible numbers, making the problem more dangerous than an obvious crash.

An audit found 83 misaligned references among 150 queries. Candidates were regenerated from independent dense and lexical routes, then reviewed and relabeled while retaining the prior label file for traceability.

With no model, embedding, or index change:

| Metric | Before label repair | After label repair |
|---|---:|---:|
| R@10 | 0.773 | 0.925 |
| MRR@10 | 0.624 | 0.847 |

## Controls introduced

- use stable content identifiers instead of array positions;
- version the corpus, queries, labels, and retrieval configuration together;
- preserve old labels and produce a before/after audit report;
- manually inspect a stratified sample before comparing pipelines;
- separate annotation changes from model or index changes;
- validate conclusions on a second query style or public benchmark when possible.

## Interpretation limits

All reported figures came from internal datasets built for a particular language, corpus, and workflow. They demonstrate disciplined engineering decisions within that setting; they do not establish universal legal-retrieval performance. The underlying data cannot be released, so this repository provides synthetic examples and reproducible metric implementations rather than a purported reproduction of proprietary results.
