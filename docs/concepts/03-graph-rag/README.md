# Graph RAG: learning path

> **Read in order**, then run [module 05](../../../modules/05-graphrag/README.md).
> Prerequisites: the [RAG learning path](../01-rag/README.md), Part A at least.

```mermaid
flowchart LR
    A["1. What is Graph RAG?"] --> B["2. How it works"] --> C["3. NetworkX vs. Neo4j"] --> M["Run module 05"]
```

| # | Page | You will learn | Time |
|---|---|---|---|
| 1 | [What is Graph RAG?](01-what-is-graph-rag.md) | What a fact is; nodes and edges; why connections need a graph; use cases, and when not to use one. | 20 min |
| 2 | [How Graph RAG works](02-how-graph-rag-works.md) | The 3 steps: extract with structured output, store, query by walking hops. | 20 min |
| 3 | [NetworkX vs. Neo4j](03-networkx-vs-neo4j.md) | In-memory graph vs. graph database; Cypher basics; combining a graph with other RAG. | 10 min |

## The whole idea on one page

![Graph RAG: extract facts with an LLM, store them as a graph, answer by finding names and walking hops](../../assets/images/03-graph-rag/graph-rag-overview.svg)

## Self-check before moving on

- [ ] What is a node, an edge, and a (subject, predicate, object) fact?
- [ ] Which questions does a graph answer better than vector search? Give one from our code.
- [ ] Why do we ask the LLM for *structured output* when extracting relationships?
- [ ] What does "walk 2 hops" mean, and what happens if you walk too many?
- [ ] When would you pick Neo4j over NetworkX?
