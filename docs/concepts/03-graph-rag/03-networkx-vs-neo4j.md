# 3. NetworkX vs. Neo4j

> ⏱ 10 min · Prerequisites: [How Graph RAG works](02-how-graph-rag-works.md) · [← How it works](02-how-graph-rag-works.md) · [Learning path](README.md) · Code: [module 05](../../../modules/05-graphrag/README.md)

## In one sentence

**NetworkX keeps the graph in your Python program's memory; Neo4j (or Amazon Neptune) is a real
graph database that saves it, scales it, and lets you query it with Cypher.**

## Why does the choice matter?

Same facts, same questions. The difference is **where the graph lives**, and that decides
whether it survives a restart, how big it can grow, and how you query it.

```
 NetworkX                                 Neo4j
 ────────                                 ─────
 your script ─► graph in RAM               your script ─► Neo4j server ─► graph on disk
 script stops → graph is gone              script stops → graph is still there
 query with Python                         query with Cypher, browse visually
```

| | NetworkX | Neo4j |
|---|---|---|
| What it is | Python library | Graph database (a server) |
| Where the graph lives | Memory (RAM) | Disk |
| Survives a restart | ❌ Rebuilt every run (13 LLM calls) | ✅ Yes |
| Size | Fits in memory | Millions of nodes |
| Query language | Python (`nx.ego_graph`) | **Cypher** |
| See it | Print it | Neo4j Browser: interactive picture |
| Setup | `uv add networkx`, nothing else | Run a Neo4j server (Desktop or Docker) |
| Good for | Learning, small codebases, quick experiments | Real systems, shared use, big data |

Other graph databases include **Amazon Neptune** (managed, on AWS), Memgraph and ArangoDB.

## Cypher in 3 patterns

Cypher draws graphs with text: `(node)` in brackets, `-[EDGE]->` as an arrow.

```cypher
-- 1. STORE: create a fact (MERGE = create only if it doesn't exist yet)
MERGE (a:Entity {name: "TaskService.complete_task"})
MERGE (b:Entity {name: "AuthService.get_current_user"})
MERGE (a)-[:CALLS]->(b)

-- 2. FIND: who calls get_current_user?
MATCH (caller)-[:CALLS]->(:Entity {name: "AuthService.get_current_user"})
RETURN caller.name

-- 3. WALK: everything within 2 hops of complete_task, in either direction
MATCH path = (:Entity {name: "TaskService.complete_task"})-[*1..2]-(:Entity)
RETURN path
```

Paste pattern 3 into the Neo4j Browser (http://localhost:7474) to *see* the call graph.

> 🔐 In `2_graphrag_neo4j.py`, names are passed as **parameters** (`$name`), never pasted into
> the query text. The relationship type can't be a parameter in Cypher, so the LLM's predicate is
> cleaned first (only `A–Z`, `0–9`, `_`). That stops a strange predicate from changing the query.

## Combining a graph with other RAG

A graph is one more retriever, so it fits the patterns you already know:

| Pattern | How | Page |
|---|---|---|
| **Hybrid** | Run graph search **and** vector/BM25 search, then merge the results | [Hybrid RAG](../01-rag/10-hybrid-rag.md) |
| **Agentic** | Give the agent three tools (`semantic_search`, `keyword_search`, `graph_search`) and let it pick per question | [Agentic RAG](../02-agentic-ai/03-agentic-rag.md) |

```
 "What does complete_task call?"         → graph_search      (connections)
 "Why can't free users add more tasks?"  → semantic_search   (meaning)
 "Invalid or expired session token"      → keyword_search    (exact text)
```

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "Neo4j is required for Graph RAG" | No. NetworkX is enough to learn and for small data. Neo4j is for persistence and scale. |
| "Writing values straight into Cypher strings is fine" | Use parameters (`$name`). Pasting text into queries allows injection, just like SQL. |
| "Rebuilding the graph every run is fine" | It costs one LLM call per file. With Neo4j, build once and reuse. |

## Check yourself

<details>
<summary>1. Your graph must survive restarts and be shared by a team. NetworkX or Neo4j?</summary>

Neo4j (or another graph database). NetworkX lives in one script's memory and disappears when it stops.
</details>

<details>
<summary>2. Read this Cypher: MATCH (a)-[:CALLS]->(b {name: "Database.get_task"}) RETURN a.name</summary>

"Find everything that calls `Database.get_task`, and return its name."
</details>

<details>
<summary>3. How would you use Graph RAG and semantic RAG together?</summary>

Hybrid: run both and merge the results. Or agentic: give the agent both as tools and let it pick
graph search for connection questions and semantic search for meaning questions.
</details>

---

[← How it works](02-how-graph-rag-works.md) · [Back to learning path](README.md) · Code: [module 05 →](../../../modules/05-graphrag/README.md) · Next: [Agentic AI →](../02-agentic-ai/README.md)
