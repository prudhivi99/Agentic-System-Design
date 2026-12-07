# Final project

> Fill this in as the course progresses. Each section of the course adds a feature
> ([course roadmap](../docs/course-roadmap.md)).

## Chosen idea: an AI coding agent (the course capstone)

The course capstone (section 5) is to **design and implement an AI coding agent**: an agent that
can find the right code, understand it, and answer questions or make changes.

```
 Find the right code   ─►  Understand it  ─►  Answer / change it  ─►  Check it
 (sections 1, 3)           (section 2)        (section 3)             (section 4)
 RAG, AST chunks,          context,           tools: read, edit,      tests, evals,
 grep                      memory             run commands            tracing
```

Modules 01 and 02 (RAG over `sample_project`) are the start of the "find the right code" part.

✍️ TODO: in your own words, what should *your* coding agent be able to do?

<details>
<summary>Other ideas considered earlier</summary>

1. **Codebase Q&A + fix agent**: extend `modules/01-rag` with grep / read / edit tools (closest to the capstone).
2. **Company knowledge assistant**: RAG over PDFs and docs, with citations and per-user permission filters.
3. **Incident / on-call assistant**: search runbooks and past postmortems for similar incidents, suggest fixes.
4. **Multi-agent research assistant**: planner, retriever and writer agents produce a report.
</details>

## Problem statement

✍️ TODO: who is the user, what pain does this solve?

## Architecture

```
✍️ TODO: ASCII diagram
```

## Design decisions

| Decision | Options considered | Chosen | Why |
|---|---|---|---|
| | | | |

## Features by module

| Course module | Feature it adds to the project |
|---|---|
| 01 – RAG | Semantic search over the codebase |
| 02 – AST chunking | Chunks = whole classes / functions |

## How to run

The capstone has **its own uv environment** (separate from the learning modules), so run
every command from inside `capstone_project/`. New to uv? See
[uv for beginners](../docs/setup/uv.md) for every command and fixes for common problems.

**Why three stores?** Each one finds code in a different way:

| Store | Finds code by | Runs where | Install needed? |
|---|---|---|---|
| ChromaDB | meaning (vectors) | inside Python, saved to `.chromadb/` | No, it's a Python package |
| Elasticsearch | exact words (BM25) | Docker container, port 9200 | Docker |
| Neo4j | connections (graph) | Docker container, ports 7474 / 7687 | Docker |

```bash
cd capstone_project
cp .env.example .env              # first time only, then fill in the keys
uv sync                           # install Python packages into capstone_project/.venv
docker compose up -d              # start Elasticsearch + Neo4j (Docker Desktop must be open)
uv run my_claude            # start the chat (only works inside capstone_project/)
```

Neo4j has a web UI at <http://localhost:7474> (log in with `NEO4J_USERNAME` / `NEO4J_PASSWORD`).
Want Neo4j in the cloud instead? `.env.example` has the Neo4j Aura settings, commented out.

### Run it from any folder (like `claude` in Claude Code)

A coding agent should work inside *other* projects, so we install `my_claude` as a
command on your PATH. Do this once:

```bash
cd capstone_project
uv tool install --editable . --python 3.12   # puts my_claude in ~/.local/bin
```

Then, in any project folder:

```bash
cd ~/some/other/project
my_claude
```

- **Editable** means the command runs the code in `my_claude/` directly, so code
  changes show up immediately. No reinstall needed.
- **After `uv add <package>`**, run `uv tool install --editable . --force --python 3.12` once. The tool
  has its own copy of the packages, and this updates it.
- **`.env` is still found**: `load_dotenv()` searches upward from `main.py`'s folder, not from
  the folder you are in, so it always reads `capstone_project/.env`.
- **`.chromadb/` is made in the folder you run from** (`persist_dir` in `config.yaml` is a
  relative path). So each project you open gets its own index.
- To remove the command: `uv tool uninstall my-claude`.

| Tutor (Poetry) | Us (uv) |
|---|---|
| `poetry install` | `uv sync` |
| `poetry add <pkg>` | `uv add <pkg>` |
| `poetry run my_claude` | `uv run my_claude` |
| `source $(poetry -C <path> env info --path)/bin/activate`, then `my_claude` | `source <path>/capstone_project/.venv/bin/activate`, then `my_claude` (same idea), **or** `uv tool install --editable . --python 3.12` once, then `my_claude` in any terminal |

```
capstone_project/
├── README.md             ← this page
├── pyproject.toml, uv.lock
├── .env.example          ← key names (copy to .env, never commit .env)
├── docker-compose.yml    ← Elasticsearch + Neo4j
└── my_claude/      ← the agent package
    ├── __init__.py       ← empty; marks the folder as a package (uv needs it)
    ├── config.yaml       ← settings that are safe to commit (models, index names)
    ├── config.py         ← loads config.yaml:  from my_claude.config import config
    ├── observability/
    │   └── logger.py     ← get_logger(): our logs at DEBUG, library logs quiet
    └── main.py           ← the chat loop: `my_claude`
```

## Evaluation (how I know it works)

✍️ TODO
