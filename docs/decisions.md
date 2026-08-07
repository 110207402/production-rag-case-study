# Selected engineering decisions

## Keep the answer flow simple

An early design proposed a sequence of confidence, evidence, answer, and grounding agents. A single evidence-grounded answer agent was selected after considering API cost, latency, orchestration complexity, and compatibility with the host platform. Additional agents would be justified only by measured failure modes.

## Use complementary retrieval routes

Dense retrieval captured semantic similarity while lexical retrieval remained important for article numbers, legal terminology, and exact phrases. Query expansion and rank fusion were evaluated as ways to improve coverage without coupling the engine to one legal collection.

## Prefer negative evidence to architectural prestige

- A paid reranker hurt first-result accuracy and MRR, so it was removed.
- A large GraphRAG experiment did not create a meaningful gain, so it was not shipped.
- Knowledge-base routing improved retrieval scores but not answer quality, so it remained experimental.

Each negative result reduced unnecessary production complexity and narrowed the next experiment.

## Move stateful indexes to stateful infrastructure

The offline BM25 prototype lived inside one long-running Python process. Containers changed the cost model: each worker could build a copy, cold starts delayed readiness, and corpus updates complicated cache invalidation. Moving lexical retrieval to a persistent database search service made the index shared, incrementally maintained, and independent of application startup.

## Build for reuse through adapters

The production implementation separated a general retrieval engine from domain adapters and registry-managed configuration. Domain-specific parsing, source policies, and prompts could change without forking the core pipeline. This allowed the legal project to become the base for a shared advanced RAG capability.
