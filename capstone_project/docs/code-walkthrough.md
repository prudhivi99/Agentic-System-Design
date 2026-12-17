# Code walkthrough: how my_claude runs, file by file

> 10 min read · Prerequisites: [the RAG pipeline](../../docs/concepts/01-rag/README.md#the-whole-idea-on-one-page-the-rag-pipeline) · [← Capstone home](../README.md) · [Architecture →](architecture.md)

## In one sentence

**my_claude runs in two stages: when it starts, it chunks, embeds and stores your code
once (stage 1); then, for every `/ask`, an agent fetches the 5 best chunks and the LLM answers
(stage 2).**

## Why read this page?

The `my_claude/` folder has 5 subfolders and about 20 files. Opening them in alphabetical order
(`agent/`, `context/`, `llm/`…) is confusing, because that's not the order they run in. This page
follows the code **in the order it runs**, so you always know where you are.

```
my_claude/
├── main.py          ← the starting point
├── agent/           ← stage 2: the LLM + its search tool
├── context/         ← stage 1 writes here (indexers), stage 2 reads here (retrievers)
├── llm/             ← both stages: the LLM and the embedder
├── observability/   ← logs only
└── config.py + config.yaml  ← settings
```

## The two stages on one page

![How my_claude runs: the my_claude command calls main.py run(); stage 1 chunks, embeds and stores once; stage 2 searches and answers for every /ask; both share the vector DB](../../docs/assets/images/capstone/capstone-two-stages.svg)

## Watch it: why we index, and why the question is embedded too

![Animation: stage 1 cuts sample_project into chunks, embeds each one into 1,536 numbers that place it on a map of meaning, and stores them; stage 2 embeds the question with the same model, places it on the same map, takes the 5 nearest chunks and gives them to the LLM; a last frame shows that a different model would place the question in the wrong spot](../../docs/assets/images/capstone/capstone-two-stages-animated.gif)

*About 60 seconds, loops. The map is a 2D picture of 1,536 numbers, so the positions are
illustrative. To change it: `docs/assets/images/_src/make_animations.py`.*

### The idea in plain words: a map

The example question is *"How does the app stop a user from creating too many tasks?"* The
answer is in `BillingService.check_task_limit()` (`billing.py`), but the question and the code
share almost no words: "too many" vs. `check_task_limit`, "stop" vs. `raise BillingError`.
A word search wouldn't find it. We need to compare **meanings**, and a computer can't do that
directly. It can only measure **distances between numbers**.

So we turn meaning into numbers. That's what the **embedding model** does: it reads a text and
writes 1,536 numbers. Think of them as **coordinates on a map of meaning**. Texts that mean
similar things get nearby coordinates.

| Question | Answer |
|---|---|
| **Why embed the chunks?** | To put every chunk on the map. Then "find similar code" becomes "find nearby points", which a computer is fast at. |
| **Why an indexer (stage 1)?** | Embedding costs time and money (an API call). The code doesn't change between questions, so we embed it **once**, store the points, and reuse them for every question. |
| **Why embed the question too (stage 2)?** | The map only has points. A sentence isn't a point, so the vector DB can't measure its distance to anything. Embedding the question gives it coordinates on the map. |
| **Why the SAME model?** | Each model draws its **own** map. Coordinates from model B mean nothing on model A's map, like GPS coordinates read on the wrong map. So both stages use the one `get_embedder()` from `llm/factory.py`. |
| **What does "nearest 5" give us?** | The 5 chunks whose meaning is closest to the question (k = 5). Only those 5 go to the LLM, not the whole codebase. |

**With vs. without each step:**

| | Without it | With it |
|---|---|---|
| Embedding | Only exact-word matches: "too many tasks" misses `check_task_limit` | Matches by meaning, even with different words |
| Indexing once (stage 1) | All 28 chunks re-embedded on **every** question: 28 embeddings per question | 28 embeddings **once**, then 1 per search (the search words) |
| Same model for the question | Question lands in a random spot → wrong chunks → wrong answer | Question lands near the code that answers it |

## Where does it start?

When you type `my_claude` in a terminal, this line in `capstone_project/pyproject.toml` decides
what runs:

```toml
[project.scripts]
my_claude = "my_claude.main:run"     # "run the function run() in my_claude/main.py"
```

So **`main.py` → `run()` is the starting point**. You never call the indexer yourself:
`run()` does it for you, in this order:

```
run()
 ├─ 1. initialize()                      ← STAGE 1: get ready (once, before any question)
 └─ 2. while True: wait for /ask ...     ← STAGE 2: answer questions (again and again)
```

## Stage 1 · Before any question: chunk, embed, store

**Triggered by:** `initialize()`, automatically, the moment my_claude starts.

```
main.py   run()
            │
main.py   initialize()             builds the LLM + the embedder        (llm/factory.py)
            │
main.py   get_or_create_index()
            │
context/indexers/factory.py        get_indexer(): reads config.yaml,
            │                      picks Chroma / Qdrant / Qdrant hybrid
            ▼
context/indexers/hybrid_qdrant.py  index_codebase(current folder)
            │
            ├─ index already has chunks?  ── yes ──► skip, reuse it (fast)
            │  no
            ├─ get_source_files()   find .py, .js, … files       (code_parser.py)
            ├─ parse_file()         CHUNKING: whole functions / classes (tree-sitter)
            ├─ embedder             EMBEDDING: text → vector             (llm/factory.py)
            └─ from_documents()     STORE into the vector DB (Qdrant)
```

- **Which folder gets indexed?** The one you run `my_claude` from (`Path.cwd()`).
- **Only the first run is slow.** Later runs find chunks already in the index and reuse them.
  The flip side: edited files aren't re-indexed yet ([known issue 1](roadmap.md#known-issues-from-the-code-review)).
- `hybrid_qdrant.py` is the default. With other settings it's `semantic_qdrant.py` or
  `semantic_chroma.py`; same steps, a different store ([Vector stores](vector-stores.md)).

## Stage 2 · When you ask: fetch k chunks, the LLM answers

**Triggered by:** you typing `/ask <question>` in the chat loop.

```
you        /ask What is the task limit for a free user?
            │
main.py    handle_query(question)
            ▼
agent/orchestrator.py   handle_query(): builds the agent and runs it
            ▼
agent/factory.py        build_agent() = LLM + tools + system prompt
            ▼
LLM        reads the question, decides: "I should search"
            │          and writes its OWN search words
            ▼
agent/tools.py          search_codebase(search words)
            ▼
context/retrievers/factory.py    get_retriever(): same store as the indexer
            ▼
context/retrievers/hybrid_qdrant.py   retrieve(q, k=5)
            │           embed the search words (SAME embedder as stage 1),
            │           fetch the top 5 chunks from Qdrant
            ▼
LLM        reads the 5 chunks → writes the answer (or searches again)
            ▼
main.py    prints the answer as Markdown
```

## The simple version vs. what my_claude really does

The simple version ("store chunks first, then fetch k chunks and give them to the LLM") is
right. my_claude adds two details:

| | Simple RAG | my_claude |
|---|---|---|
| Who writes the search words? | Your question is searched as is | The **LLM** writes its own search words (it's an [agent](../../docs/concepts/02-agentic-ai/03-agentic-rag.md)) |
| How many searches? | Exactly one | One or more: if 5 chunks aren't enough, the LLM searches again |
| Which embedder for the question? | Must be the same as for the chunks | The same one: both stages get it from `llm/factory.py` |
| When does indexing run? | A separate script you run first | Automatically at start-up, skipped if the index exists |

## What each folder is for

![The folders as a library: indexers are the librarian, the vector DB is the shelf, retrievers are the fetcher, agent is the reader, llm is the brain](../../docs/assets/images/capstone/capstone-library.svg)

| Folder / file | Job | Stage |
|---|---|---|
| `main.py` | Starting point: start-up, then the chat loop | both |
| `context/indexers/` | **Write**: files → chunks → vectors → vector DB | 1 |
| `context/retrievers/` | **Read**: question → top 5 chunks from the vector DB | 2 |
| `agent/` | The LLM + its search tool; `handle_query()` is the entry point | 2 |
| `llm/` | Builds the LLM and the embedder from `config.yaml` | both |
| `observability/` | Logging only (`get_logger`); not a step in the flow | both |
| `config.py` + `config.yaml` | Settings: which model, which store (Chroma / Qdrant), semantic or hybrid | both |

**Read the code in this order:** `main.py` → `context/indexers/factory.py` →
`context/indexers/code_parser.py` → `context/indexers/hybrid_qdrant.py` →
`agent/orchestrator.py` → `agent/factory.py` → `agent/tools.py` →
`context/retrievers/factory.py` → `context/retrievers/hybrid_qdrant.py`.

## Common beginner mistakes

| Mistake | Why it's wrong | Instead |
|---|---|---|
| Looking for a separate "run the indexer" script | There isn't one: `initialize()` indexes at start-up | Start at `main.py` → `run()` |
| Thinking every start re-indexes | The indexer reuses an index that already has chunks | Delete `.chromadb/` or the Qdrant collection to rebuild |
| Thinking the question goes straight to the vector DB | The LLM first decides to search and writes its own words | Follow `handle_query()` → agent → `search_codebase` |
| Reading folders alphabetically | `agent/` runs *after* `context/indexers/` | Use the reading order above |
| Expecting `observability/` to change answers | It only writes logs | Skip it on a first read |

## Check yourself

<details>
<summary>1. You type <code>my_claude</code>. Which function runs first, and how does Python know?</summary>

`run()` in `my_claude/main.py`. The line `my_claude = "my_claude.main:run"` under
`[project.scripts]` in `pyproject.toml` tells Python which function the command calls.
</details>

<details>
<summary>2. Where exactly are chunking, embedding and storing triggered?</summary>

In stage 1: `run()` → `initialize()` → `get_or_create_index()` → `get_indexer()` →
`index_codebase()`. Inside it: `parse_file()` chunks, the embedder embeds, and
`from_documents()` (Qdrant) or `upsert()` (Chroma) stores.
</details>

<details>
<summary>3. You run my_claude twice in the same folder. What happens the second time?</summary>

Stage 1 sees the index already has chunks and skips chunking and embedding, so start-up is fast.
(Changed files are not noticed yet.)
</details>

<details>
<summary>4. Why must the question be embedded with the same embedder as the chunks?</summary>

Vectors from different models live in different "spaces", so their distances mean nothing. Both
stages call `get_embedder()` from `llm/factory.py`, so they always match.
</details>

<details>
<summary>5. Which folder would you change to add Elasticsearch search? Which to add a "read file" tool?</summary>

Elasticsearch: `context/` (a new indexer + retriever, and one `elif` in each factory). A new tool:
`agent/tools.py`, then add it to `tools=[…]` in `agent/factory.py`.
</details>

---

> [← Capstone home](../README.md) · [Architecture →](architecture.md) · [Vector stores](vector-stores.md)
