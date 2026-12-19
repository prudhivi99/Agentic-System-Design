# my_claude: the capstone AI coding agent

> **A small Claude Code, built step by step while learning the course.** It indexes the
> codebase in the folder you run it from, answers questions about that code, and (later)
> changes it. Course section 5: *design and implement an AI coding agent*
> ([course roadmap](../docs/course-roadmap.md)).

| | |
|---|---|
| 📍 **Status** | Phases 1–3 work: indexing, `/ask` (an agent with tools), hybrid search with Qdrant · Also done: chat memory with summaries, file and terminal tools ([tools](docs/tools.md)), GitHub + filesystem MCP servers ([MCP](docs/mcp.md)) · Phase 4 (code graph) is next · [full roadmap](docs/roadmap.md) |
| 🧭 **New here?** | Read this page, then the [code walkthrough](docs/code-walkthrough.md) (how it runs, file by file), then [Architecture](docs/architecture.md). Words you don't know → [glossary](../docs/glossary.md) |
| 🛠️ **Run it** | [Setup and running](docs/setup.md) |

## What it does (and will do)

```
 Find the right code   ─►  Understand it   ─►  Answer / change it  ─►  Check it
 (course sections 1, 3)    (section 2)          (section 3)             (section 4)
 RAG, AST chunks,          context,             tools: read, edit,      tests, evals,
 hybrid, graph             memory               run commands            tracing
```

## Architecture at a glance

![Animation of the whole my_claude flow: start-up steps 1 to 6 (start, open memory, chunk, embed into Qdrant, start MCP servers and build the agent, ready), then the /ask steps 7 to 14 (ask, question + history + tools to the LLM, the LLM decides, the app runs the tool, hybrid search returns the top 5 chunks, enough?, answer, save to memory)](../docs/assets/images/capstone/capstone-flow-animated.gif)

**1–6** run once at start-up; **7–14** run on every `/ask`. The LLM is the **brain** (it decides
which tool to use); the app is the **hands** (it runs the tool and sends the result back). Each
step explained, with the code: [Architecture](docs/architecture.md#the-whole-system-in-one-picture).

![my_claude architecture: chat loop on top of context, LLM and support components; built parts solid, planned parts dashed](../docs/assets/images/capstone/capstone-architecture.svg)

Solid boxes are built; dashed boxes are planned. How each part works, the code map and the
`/ask` flow step by step: [Architecture](docs/architecture.md).

Chunks are stored in **Qdrant** (default: hybrid search, meaning + exact words) or
**ChromaDB** (meaning only, no setup); `config.yaml` picks. The difference, with diagrams:
[Vector stores](docs/vector-stores.md).

## Quick start

```bash
cd capstone_project
```

```bash
cp .env.example .env      # first time: add OPENAI_API_KEY, QDRANT_URL, QDRANT_API_KEY
```

```bash
uv sync
```

```bash
uv run my_claude
```

No Qdrant yet? Set `vector_store.provider: chroma` in `my_claude/config.yaml`.
Then try `/ask What does this project do?`, `/show_index` to see the indexed chunks, or `/exit` to quit. Ask a follow-up (`/ask What are the functions inside it?`): it remembers the conversation ([how](docs/memory.md)); `/new_session` starts a fresh one. Want to watch it run line by line? [Debug it with breakpoints](docs/code-walkthrough.md#debug-it-step-through-with-breakpoints). Running it from
other projects, Docker, Neo4j Aura and more: [Setup and running](docs/setup.md).

## Folder map

```
capstone_project/
├── README.md               ← you are here
├── docs/
│   ├── code-walkthrough.md ← start here: the two stages, file by file
│   ├── architecture.md     ← every component, the start-up and /ask flows
│   ├── setup.md            ← install, run (here or from any project), stores, settings
│   ├── vector-stores.md    ← ChromaDB vs. Qdrant, semantic vs. hybrid
│   ├── memory.md           ← short-term memory: checkpointer, thread_id, sessions
│   ├── tools.md            ← why tools; our own tools (search, files, terminal) and their risks
│   ├── mcp.md              ← MCP: GitHub + filesystem servers plugged in (animated)
│   ├── roadmap.md          ← 7 build phases + known issues
│   └── decisions.md        ← why each tool was chosen
├── pyproject.toml, uv.lock ← its own uv project (Python 3.12)
├── .env.example            ← key names (copy to .env, never commit .env)
├── docker-compose.yml      ← Elasticsearch + Neo4j (Neo4j for phase 4)
└── my_claude/              ← the agent package
    ├── main.py             ← the chat loop: `my_claude`
    ├── config.yaml         ← settings that are safe to commit (models, index names)
    ├── config.py           ← loads config.yaml:  from my_claude.config import config
    ├── agent/
    │   ├── orchestrator.py ← handle_query(): the entry point for /ask
    │   ├── factory.py      ← build_agent(): LLM + tools + system prompt
    │   └── tools.py        ← @tool search_codebase
    ├── llm/
    │   └── factory.py      ← get_llm(), get_embedder(): OpenAI or Anthropic
    ├── context/
    │   ├── qdrant_collection.py    ← Qdrant collection name per project + mode
    │   ├── indexers/       ← WRITE path: build the index
    │   │   ├── factory.py          ← get_indexer(): picks one of the 3 below from config.yaml
    │   │   ├── code_parser.py      ← tree-sitter: files → function / class chunks
    │   │   ├── semantic_chroma.py  ← chunks → embeddings → ChromaDB
    │   │   ├── semantic_qdrant.py  ← chunks → embeddings → Qdrant
    │   │   └── hybrid_qdrant.py    ← chunks → embeddings + BM25 vectors → Qdrant
    │   └── retrievers/     ← READ path: find chunks for a question
    │       ├── factory.py          ← get_retriever(): matches the indexer
    │       ├── semantic_chroma.py  ← retrieve(query, k=5) by meaning
    │       ├── semantic_qdrant.py  ← retrieve(query, k=5) by meaning
    │       └── hybrid_qdrant.py    ← retrieve(query, k=5): meaning + BM25, merged with RRF
    └── observability/
        └── logger.py       ← get_logger(): our logs at DEBUG, library logs quiet
```

## Features by course module

| Course module | What it adds to my_claude | Phase | Status |
|---|---|---|---|
| 01 – RAG | Semantic search over the codebase | 1–2 | ✅ index · ✅ `/ask` |
| 02 – AST chunking | Chunks = whole functions / classes (tree-sitter, many languages) | 1 | ✅ |
| 03 / 04 – Lexical, hybrid | Qdrant: BM25 sparse vectors + dense, merged with RRF ([vector stores](docs/vector-stores.md)) | 3 | ✅ |
| 05 – Graph RAG | Neo4j code graph: calls, imports | 4 | ⚪ |
| Agentic AI | `/ask` is an agent with 9 tools: search, files, terminal ✅ ([tools](docs/tools.md)); grep, partial edit and ask-before-acting to come | 2, 5 | 🟡 |
| Context engineering | Chat memory: SQLite checkpointer + sessions ✅ ([memory](docs/memory.md)); summaries to come | 6 | 🟡 |
| RAG evals, LLMOps | Golden dataset, metrics, tracing | 7 | ⚪ |

## Problem statement

✍️ TODO (in your own words): who is the user, and what pain does this solve? What should *your*
coding agent be able to do that a plain chatbot can't?

## Evaluation (how I know it works)

✍️ TODO: which questions will you test it with? (Start from T1–T10 in
[module 01's test cases](../modules/01-rag/test_cases.md), and see [phase 7](docs/roadmap.md#phase-7--evals--tracing).)

<details>
<summary>Other ideas considered earlier</summary>

1. **Codebase Q&A + fix agent**: extend `modules/01-rag` with grep / read / edit tools (this became my_claude).
2. **Company knowledge assistant**: RAG over PDFs and docs, with citations and per-user permission filters.
3. **Incident / on-call assistant**: search runbooks and past postmortems for similar incidents, suggest fixes.
4. **Multi-agent research assistant**: planner, retriever and writer agents produce a report.
</details>
