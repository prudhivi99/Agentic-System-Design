# 2. How Graph RAG works

> ⏱ 20 min · Prerequisites: [What is Graph RAG?](01-what-is-graph-rag.md) · [← What is Graph RAG?](01-what-is-graph-rag.md) · [Learning path](README.md) · [Next: NetworkX vs. Neo4j →](03-networkx-vs-neo4j.md)

## In one sentence

**An LLM extracts (subject, predicate, object) facts from each file into a graph once; for every
question, we find the names it mentions, walk a few hops around them, and hand those facts to the LLM.**

## Why these steps?

A graph needs **facts** before it can answer anything, and code doesn't come with a list of
facts. So step 1 *creates* them, step 2 *stores* them, and step 3 *uses* them:

![Graph RAG in 3 steps: extract, store, query](../../assets/images/03-graph-rag/graph-rag-overview.svg)

```
 ══ PREPARE (once, at startup) ═══════════════════════════════
  1. Load whole files → 2. EXTRACT facts (LLM, structured output) → 3. STORE as a graph
 ══ ANSWER (every question) ═══════════════════════════════════
  4. Find code names in the question → walk N hops → facts → 5. QnA agent answers
```

Compare with [semantic RAG](../../../modules/README.md): no chunking and no embeddings. The
"index" is the graph, and "search" is walking it.

## Step 1 · Extract facts with structured output

An LLM reads each file and lists its relationships. But if you just ask *"what are the
relationships?"*, you get a paragraph of free text, different every time, that your code must
somehow parse. Instead, we give the LLM a **form to fill in**: a schema.

![Free text varies and must be parsed; structured output fills a Pydantic schema with the same checked shape every time](../../assets/images/03-graph-rag/structured-output.svg)

```python
class Relationship(BaseModel):        # Pydantic: typed fields, checked automatically
    subject: str                      # "TaskService.complete_task"
    predicate: str                    # "CALLS"
    obj: str                          # "AuthService.get_current_user"

class GraphDocument(BaseModel):
    relationships: list[Relationship]

extractor = create_agent(llm, tools=[], response_format=GraphDocument, system_prompt=...)
result["structured_response"].relationships    # → a real Python list, no parsing
```

| Free text | Structured output |
|---|---|
| "TaskService seems to call…" | `{"subject": …, "predicate": "CALLS", "obj": …}` |
| Different wording every time | Same shape every time |
| Your code guesses | **Type checking**: wrong or missing fields are caught |

It's the same idea as asking an LLM for an email as `{"subject": …, "body": …}` instead of one
blob of text. Structured output is useful far beyond graphs, whenever code needs to use what an
LLM wrote.

> 💡 The LLM is only one way to extract facts. For Python code you could also get calls and
> definitions from the **AST** ([RAG page 7](../01-rag/07-chunking-code-with-ast.md)): exact and
> free, but blind to anything not written as code. The LLM version also works for documents,
> emails and tickets.

## Step 2 · Store the facts as a graph

Each fact becomes an arrow: `subject ──predicate──► obj`. Both ends become nodes (created once,
reused after that).

| Store | What it is | In module 05 |
|---|---|---|
| **NetworkX** | A Python library: the graph lives in memory, gone when the script stops | `1_graphrag.py` |
| **Neo4j** | A graph database: saved on disk, queryable with Cypher, has a visual browser | `2_graphrag_neo4j.py` |

More on choosing: [NetworkX vs. Neo4j](03-networkx-vs-neo4j.md).

## Step 3 · Answer a question by walking the graph

```
 "What happens when I call complete_task?"
        │
        ▼
 a. ENTITY EXTRACTION (LLM, structured output: list of names) → ["complete_task"]
        │
        ▼
 b. MATCH names to nodes                    → TaskService.complete_task
        │
        ▼
 c. WALK N hops around it (N = --depth)     → every fact within N steps
        │
        ▼
 d. facts + question → QnA agent → answer
```

![A knowledge graph of our code around TaskService.complete_task, 1 hop](../../assets/images/03-graph-rag/code-graph-example.svg)

With **1 hop** from `complete_task`, the agent gets the 6 methods it calls (across 5 classes) and
learns that `get_current_user` can raise `AuthError`. That's enough to trace *"what happens if
the session token is invalid"*, the cross-file question from your `k=1` experiment in module 02.

### How many hops?

Hops work like `k` in normal RAG: too few misses things, too many floods the prompt.

| Depth | You get | Good for |
|---|---|---|
| 1 | Direct neighbours | "What does X call?", "Who calls X?" |
| 2 (default) | Neighbours of neighbours | Short call chains |
| 3+ | Grows very fast (can be half the codebase) | Rarely worth it; module 05 caps context at 150 facts |

## Pitfalls (and how module 05 handles them)

| Pitfall | What goes wrong | Fix in module 05 |
|---|---|---|
| Empty or tiny entity names | `""` or `"a"` is *contained in* every node name, so everything matches | Ignore names shorter than 3 characters |
| Several relations between the same two nodes | A simple graph keeps one edge, so `CALLS` overwrites `IMPORTS` | `MultiDiGraph` keeps them all |
| Inconsistent names from the LLM | `get_current_user` vs. `AuthService.get_current_user` become two nodes | Prompt asks for `ClassName.method`; partial matching |
| Huge neighbourhoods | Thousands of facts in the prompt | Cap at 150 facts |
| Missing facts | The LLM skipped a relationship, so the graph can't find it | Check with test questions; consider AST extraction for code |

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "The LLM searches the graph" | Your code walks the graph. The LLM only extracts facts (step 1), names (step 3a), and writes the answer. |
| "Structured output is only for graphs" | It's for any time code needs LLM output in a fixed shape: forms, emails, classifications. |
| "Building the graph is free" | One LLM call per file. Build once, reuse (Neo4j keeps it between runs). |
| "If the graph says nothing, the code has nothing" | It may just be a missing fact. "No relevant graph data" ≠ "doesn't exist". |

## Check yourself

<details>
<summary>1. Why ask for structured output instead of a plain-text list of relationships?</summary>

So you get the same typed shape every time (subject, predicate, object), checked automatically,
which code can use directly without guessing how to parse free text.
</details>

<details>
<summary>2. A question mentions no code names at all ("how do limits work?"). What happens in Graph RAG?</summary>

Entity extraction returns little or nothing, so there's no starting node and no facts. Graph RAG
needs names to start from; semantic search is the better tool here (or combine both).
</details>

<details>
<summary>3. Depth 2 returns 400 facts and the answers get worse. What do you change?</summary>

Lower the depth to 1, or cap the number of facts. Too many hops floods the prompt with noise,
just like too large a k.
</details>

---

[← What is Graph RAG?](01-what-is-graph-rag.md) · [Back to learning path](README.md) · [Next: NetworkX vs. Neo4j →](03-networkx-vs-neo4j.md)
