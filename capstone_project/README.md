# my_claude: the capstone AI coding agent

> **A small Claude Code, built step by step while learning the course.** It indexes the
> codebase in the folder you run it from, answers questions about that code, and (later)
> changes it. Course section 5: *design and implement an AI coding agent*
> ([course roadmap](../docs/course-roadmap.md)).

| | |
|---|---|
| 📍 **Status** | Phase 1 (indexing) works · Phase 2 (`/ask`) is next · [full roadmap](docs/roadmap.md) |
| 🧭 **New here?** | Read this page, then [Architecture](docs/architecture.md). Words you don't know → [glossary](../docs/glossary.md) |
| 🛠️ **Run it** | [Setup and running](docs/setup.md) |

## What it does (and will do)

```
 Find the right code   ─►  Understand it   ─►  Answer / change it  ─►  Check it
 (course sections 1, 3)    (section 2)          (section 3)             (section 4)
 RAG, AST chunks,          context,             tools: read, edit,      tests, evals,
 hybrid, graph             memory               run commands            tracing
```

## Architecture at a glance

![my_claude architecture: chat loop on top of context, LLM and support components; built parts solid, planned parts dashed](../docs/assets/images/capstone/capstone-architecture.svg)

Solid boxes are built; dashed boxes are planned. How each part works:
[Architecture](docs/architecture.md).

## Quick start

```bash
cd capstone_project
```

```bash
cp .env.example .env      # first time: add OPENAI_API_KEY
```

```bash
uv sync
```

```bash
uv run my_claude
```

Then type `/show_semantic_index` to see the indexed chunks, or `/exit` to quit. Running it from
other projects, Docker, Neo4j Aura and more: [Setup and running](docs/setup.md).

## Folder map

```
capstone_project/
├── README.md               ← you are here
├── docs/
│   ├── architecture.md     ← every component, the start-up and /ask flows
│   ├── setup.md            ← install, run (here or from any project), stores, settings
│   ├── roadmap.md          ← 7 build phases + known issues
│   └── decisions.md        ← why each tool was chosen
├── pyproject.toml, uv.lock ← its own uv project (Python 3.12)
├── .env.example            ← key names (copy to .env, never commit .env)
├── docker-compose.yml      ← Elasticsearch + Neo4j (phases 3 and 4)
└── my_claude/              ← the agent package
    ├── main.py             ← the chat loop: `my_claude`
    ├── config.yaml         ← settings that are safe to commit (models, index names)
    ├── config.py           ← loads config.yaml:  from my_claude.config import config
    ├── llm/
    │   └── factory.py      ← get_llm(), get_embedder(): OpenAI or Anthropic
    ├── context/indexers/
    │   ├── code_parser.py      ← tree-sitter: files → function / class chunks
    │   └── semantic_chroma.py  ← chunks → embeddings → ChromaDB
    └── observability/
        └── logger.py       ← get_logger(): our logs at DEBUG, library logs quiet
```

## Features by course module

| Course module | What it adds to my_claude | Phase | Status |
|---|---|---|---|
| 01 – RAG | Semantic search over the codebase | 1–2 | ✅ index · 🟡 `/ask` |
| 02 – AST chunking | Chunks = whole functions / classes (tree-sitter, many languages) | 1 | ✅ |
| 03 / 04 – Lexical, hybrid | Elasticsearch BM25 + RRF merge | 3 | ⚪ |
| 05 – Graph RAG | Neo4j code graph: calls, imports | 4 | ⚪ |
| Agentic AI | Tools: read, grep, edit, run tests; pick a search per question | 5 | ⚪ |
| Context engineering | Chat memory, summaries | 6 | ⚪ |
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
