# Module 05 – Graph RAG

> 📚 **Read first: the [Graph RAG learning path](../../docs/concepts/03-graph-rag/README.md)** (3 short pages).
>
> 🧩 **How this module differs from the others, step by step:** [modules/README](../README.md).

> 🔗 Based on the design of the course's reference code
> ([8_graphrag.py](https://github.com/keertipurswani/AgenticAISystemDesignBatch2/blob/main/rag/8_graphrag.py),
> [9_graphrag_neo4j.py](https://github.com/keertipurswani/AgenticAISystemDesignBatch2/blob/main/rag/9_graphrag_neo4j.py)),
> rewritten for this repo, with fixes for empty / very short entity names and for multiple
> relationships between the same two nodes.

## 1. What problem does this solve?

Modules 01–04 find chunks that *look like* the question. They can't follow **connections**:
"what does `complete_task` call?", "who calls `get_current_user`?", "do scheduled tasks notify?"
(T7). Here an LLM extracts relationships from each file into a **graph**, and questions are
answered by walking the graph.

> ✍️ TODO (in my own words): which of my earlier questions should work better with a graph?

## 2. Key concepts (in my own words)

- **Fact / triple**: `(subject, predicate, object)`, e.g. `TaskService.complete_task -CALLS-> AuthService.get_current_user`.
- **Structured output**: the LLM fills a Pydantic schema (`Relationship`, `GraphDocument`,
  `Entities`) instead of writing free text. The answer comes back as Python objects.
- **Entity extraction**: an LLM call that pulls code names out of the question.
- **Hops / depth**: how far to walk from a matched node (`--depth`, default 2).
- **NetworkX vs. Neo4j**: graph in memory vs. graph database.

> ✍️ TODO: explain in your own words why we ask for structured output instead of free text.

## 3. Architecture diagram

```
 PREPARE (once)
 sample_project/*.py ─► whole files ─► LLM + GraphDocument schema ─► facts ─► graph
   (13 files)          (no chunking)    (1 call per file)                     NetworkX (1_) or Neo4j (2_)

 ANSWER (every question)
 You ─► LLM + Entities schema ─► names ─► match nodes ─► walk N hops ─► facts (≤150) ─► QnA agent ─► answer
```

## 4. How to run

From the repo root (needs `OPENAI_API_KEY` in `.env`):

```bash
uv sync
```

```bash
uv run modules/05-graphrag/1_graphrag.py              # NetworkX, in memory
```

```bash
uv run modules/05-graphrag/1_graphrag.py --depth 1    # only direct neighbours
```

For the Neo4j version, start Neo4j first (Neo4j Desktop, or Docker), then set `NEO4J_URI`,
`NEO4J_USERNAME`, `NEO4J_PASSWORD` in `.env` (see `.env.example`):

```bash
docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/your-password neo4j:5
```

```bash
uv run modules/05-graphrag/2_graphrag_neo4j.py
```

Then open http://localhost:7474 and run `MATCH (a)-[r]->(b) RETURN a, r, b LIMIT 100` to see the graph.

Questions to try:
- What happens when I call complete_task?
- Which methods call get_current_user?
- Do tasks created by TaskScheduler.tick send notifications? (T7)
- What does BillingService depend on?

## 5. What I tried / experiments

| Question | Module 01 / 04 answer | Graph RAG answer | Notes |
|---|---|---|---|
| "What happens when I call complete_task?" | ✍️ TODO | ✍️ TODO | call chain |
| "Which methods call get_current_user?" | ✍️ TODO | ✍️ TODO | reverse direction |
| T7: "Do scheduled tasks send notifications?" | ✍️ TODO | ✍️ TODO | a missing edge is the answer |
| "Why can't free users create more tasks?" | ✍️ TODO | ✍️ TODO | meaning, not connections |
| `--depth 1` vs. `--depth 3` on the same question | | ✍️ TODO | how many facts? |

Also look at the printed graph size (nodes, relationships) after extraction.

> ✍️ TODO: did the LLM name things consistently (`ClassName.method`)? Find one fact it got wrong or missed.

## 6. What went wrong & how I fixed it

✍️ TODO

## 7. Questions I still have

- Would facts extracted with the AST (exact, free) work better than LLM facts for code?
- How do I combine the graph with semantic search (hybrid), or give it to an agent as a tool?
- ✍️ TODO

## 8. How this could be used in my final project

✍️ TODO: an AI coding agent needs to know what a change affects. How could a call graph help?
