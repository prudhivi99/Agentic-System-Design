# 1. What is Graph RAG?

> ⏱ 20 min · Prerequisites: [RAG learning path](../01-rag/README.md) (Part A) · [← Learning path](README.md) · [Next: How Graph RAG works →](02-how-graph-rag-works.md)

## In one sentence

**Graph RAG stores the _relationships_ between things (who calls what, who depends on whom) as a
graph, and answers questions by following those connections.**

## Why do we need it?

Vector search and keyword search find chunks that **look like** the question. But some questions
are about **how things connect**:

- "What happens when I call `complete_task`?" (a chain of calls across files)
- "Which methods use `get_current_user`?" (everything pointing *to* one thing)
- "Do scheduled tasks send notifications?" (test **T7**: is there a path from A to B?)

The answer isn't in any **single** chunk. It's in the **links between** chunks, and plain RAG
doesn't store links:

![For test T7, vector search returns separate chunks and the missing connection is easy to miss; graph search shows tick has no edge to notifications](../../assets/images/03-graph-rag/vector-vs-graph.svg)

## What is a fact?

A **fact** is the smallest piece of knowledge a graph stores: **one short statement with three
parts**, *something → relates to → something else*.

![A fact has three parts: subject, predicate, object; one fact becomes one arrow in the graph](../../assets/images/03-graph-rag/what-is-a-fact.svg)

| Part | Means | "Alice works at Acme." | Our code |
|---|---|---|---|
| **Subject** | Who or what the fact is about | `Alice` | `TaskService.complete_task` |
| **Predicate** | The relationship (a verb, in CAPITALS) | `WORKS_AT` | `CALLS` |
| **Object** | Who or what it points to | `Acme` | `AuthService.get_current_user` |

Because it always has exactly three parts, a fact is also called a **triple**, written as
`(subject, predicate, object)`.

### From one fact to a graph

Each fact becomes **one arrow**: the subject and object are the dots (**nodes**), and the
predicate is the label on the arrow (**edge**):

```
 (TaskService.complete_task, CALLS, AuthService.get_current_user)
                       │
                       ▼
 [TaskService.complete_task] ──CALLS──► [AuthService.get_current_user]
```

Add more facts that share names, and the arrows join up into a graph:

```
 (complete_task,    CALLS,  get_current_user)
 (get_current_user, RAISES, AuthError)
                       │
                       ▼
 [complete_task] ──CALLS──► [get_current_user] ──RAISES──► [AuthError]
                    ↑ shared name: the two facts connect here
```

That's how Graph RAG can answer *"what can go wrong in `complete_task`?"*: it follows two
arrows (2 hops) and finds that an invalid token makes `get_current_user` raise `AuthError`. That
path isn't written in any single fact; the **chain** of facts shows it.

### Why store facts instead of paragraphs?

| Paragraph (chunk) | Fact |
|---|---|
| "The task service's complete method first resolves the current user via the auth service, which…" | `(complete_task, CALLS, get_current_user)` |
| Long, many ideas mixed together | One idea, nothing else |
| Hard to link to other chunks | Shares names with other facts, so they connect |
| Found by *similar wording* | Found by *following connections* |

In module 05, a fact is exactly the `Relationship` schema the LLM fills in for each file:
`subject`, `predicate`, `obj` ([How Graph RAG works](02-how-graph-rag-works.md#step-1--extract-facts-with-structured-output)).

## What is a graph?

Just **dots and arrows**:

| Word | Meaning | Example from our code |
|---|---|---|
| **Node** | A thing | `TaskService`, `AuthService.get_current_user`, `billing.py` |
| **Edge** | An arrow between two things, with a label | `CALLS`, `DEFINES`, `RAISES`, `DEPENDS_ON` |
| **Fact (triple)** | One edge written as (subject, predicate, object) | (`TaskService.complete_task`, `CALLS`, `AuthService.get_current_user`) |
| **Hop** | One step along an arrow | `complete_task` → `get_current_user` = 1 hop |
| **Knowledge graph** | All the facts together | Our whole codebase as dots and arrows |

![A knowledge graph of our code around TaskService.complete_task](../../assets/images/03-graph-rag/code-graph-example.svg)

Graphs can also be **circular**: A calls B, B calls C, C calls A. That's fine; a graph has no
"top" or "bottom", unlike a tree (such as the AST from [RAG page 7](../01-rag/07-chunking-code-with-ast.md)).

## With vs. without a graph

| Question | Vector / keyword RAG | Graph RAG |
|---|---|---|
| "What does `check_task_limit` do?" | ✅ finds the function's chunk | ✅ (but vector is enough) |
| "What does `complete_task` call?" | ⚠️ one big chunk, the LLM must read it all | ✅ 6 `CALLS` edges, one hop |
| "Who calls `get_current_user`?" | ❌ callers are spread across many chunks | ✅ follow the arrows backwards |
| "Do scheduled tasks notify?" (T7) | ⚠️ needs two chunks and careful reading | ✅ `tick` has no edge to notifications |
| "Why can't free users make more tasks?" | ✅ meaning-based search shines | ⚠️ needs the right names in the question |

## Use cases

| Use case | Nodes | Edges | Example question |
|---|---|---|---|
| **Code** (our module 05) | Classes, methods, files | `CALLS`, `IMPORTS`, `DEPENDS_ON` | "Trace everything `complete_task` triggers" |
| **Relationships in data** | Customers, orders, products | `BOUGHT`, `RETURNED` | "Which customers bought products that were later recalled?" |
| **Social media** | People | `FOLLOWS`, `FRIEND_OF` | "Friends of friends who like AI" |
| **Maps** | Places | `ROAD_TO` (with distance) | "Shortest way from A to B" |
| **Workflows** | Steps, services | `NEXT`, `TRIGGERS` | "What runs after an order is paid?" |

For code, graphs are great at **dependencies** and **call hierarchies**: who calls whom, what
depends on what, what breaks if I change this.

## When NOT to use Graph RAG

| Situation | Better choice | Why |
|---|---|---|
| Questions about meaning in plain words ("how do refunds work?") | Semantic RAG | The answer is a paragraph, not a connection |
| Exact names, error messages | Lexical RAG | Simpler and cheaper |
| Data with few real relationships (a pile of FAQs) | Semantic / hybrid RAG | Nothing to connect |
| Tight budget, huge documents | Start without a graph | Extracting facts costs one LLM call per file |

Often the best answer is **both**: graph search for connections, vector search for content
([NetworkX vs. Neo4j § combining](03-networkx-vs-neo4j.md#combining-a-graph-with-other-rag)).

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "Graph RAG replaces vector RAG" | It answers a different kind of question (connections). Many systems use both. |
| "A graph is a kind of tree" | Trees have one root and no cycles. Graphs can have cycles (A → B → A). |
| "More hops = better answer" | Each hop adds many more facts; 3–4 hops can pull in half the codebase. |
| "The graph knows the code's meaning" | It only knows the facts that were extracted. A missing fact = a missing connection. |

## Check yourself

<details>
<summary>1. Write one fact from our code as (subject, predicate, object).</summary>

For example (`TaskService.complete_task`, `CALLS`, `AuthService.get_current_user`), or
(`AuthService.get_current_user`, `RAISES`, `AuthError`).
</details>

<details>
<summary>1b. "Bob manages Alice." Split it into subject, predicate and object.</summary>

Subject `Bob`, predicate `MANAGES`, object `Alice`, as one fact: `(Bob, MANAGES, Alice)`. In the
graph: `[Bob] ──MANAGES──► [Alice]`.
</details>

<details>
<summary>2. "Who calls get_current_user?" Why is this hard for vector search?</summary>

The callers are in many different chunks (`create_task`, `complete_task`, `delete_task`…), and
none of them looks much like the question. A graph just follows the `CALLS` arrows that point to
`get_current_user`.
</details>

<details>
<summary>3. Name a question where a graph does NOT help.</summary>

"How does the app stop users from creating too many tasks?" It's about meaning, not connections,
and it names no code entity to start from. Semantic search is better.
</details>

---

[← Learning path](README.md) · [Next: How Graph RAG works →](02-how-graph-rag-works.md)
