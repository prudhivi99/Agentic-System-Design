# Setup and running

> [← Capstone home](../README.md) · New to uv? Read [uv for beginners](../../docs/setup/uv.md) first.

The capstone has **its own uv environment**, separate from the learning modules. Run every
command from **inside `capstone_project/`**.

## 1. First-time setup

```bash
cd capstone_project
```

```bash
cp .env.example .env          # then fill in the keys (OPENAI_API_KEY at least)
```

```bash
uv sync                       # installs Python 3.12 + packages into capstone_project/.venv
```

```bash
docker compose up -d          # starts Elasticsearch + Neo4j (Docker Desktop must be open)
```

> ⚠️ Set `NEO4J_PASSWORD` in `.env` (8+ characters) **before** the first `docker compose up`.
> Neo4j only sets the password once; to change it later: `docker compose down -v`.

> 💡 Right now only ChromaDB is used by the code. Elasticsearch and Neo4j are ready for
> phases 3 and 4 of the [roadmap](roadmap.md), so `docker compose up` can wait until then.

## 2. Run it

![Two ways to run my_claude: inside capstone_project with uv run, or installed as a tool from any project](../../docs/assets/images/capstone/capstone-run-modes.svg)

### A · Inside the capstone folder (while developing)

```bash
uv run my_claude
```

This indexes `capstone_project/` itself (the folder you're in).

### B · From any project, like `claude` in Claude Code

A coding agent should work inside *other* projects, so install `my_claude` as a command on your
PATH, once:

```bash
uv tool install --editable . --python 3.12      # puts my_claude in ~/.local/bin
```

Then, in any project folder:

```bash
cd ~/some/other/project
my_claude
```

- **Editable** means the command runs the code in `my_claude/` directly, so code changes show
  up immediately. No reinstall needed.
- **After `uv add <package>`**, run `uv tool install --editable . --force --python 3.12` once. The
  tool has its own copy of the packages, and this updates it.
- **`.env` is still found**: `load_dotenv()` searches upward from `main.py`'s folder, not from
  the folder you're in, so it always reads `capstone_project/.env`.
- **`.chromadb/` is made in the folder you run from** (`persist_dir` in `config.yaml` is a
  relative path), so each project gets its own index.
- To remove the command: `uv tool uninstall my-claude`.

## 3. Commands inside the chat

| Command | What it does | Status |
|---|---|---|
| `/ask <question>` | Ask about the codebase: the agent searches and answers with file and line references | ✅ |
| `/show_semantic_index` | Show every chunk: file, name, lines, first 5 embedding numbers | ✅ |
| `/exit` or `/quit` | Quit | ✅ |

## 4. The three stores

| Store | Finds code by | Runs where | Install needed? | Used yet? |
|---|---|---|---|---|
| ChromaDB | meaning (vectors) | inside Python, saved to `.chromadb/` | No, it's a Python package | ✅ |
| Elasticsearch | exact words (BM25) | Docker container, port 9200 | Docker | phase 3 |
| Neo4j | connections (graph) | Docker container, ports 7474 / 7687 | Docker | phase 4 |

Neo4j has a web UI at <http://localhost:7474> (log in with `NEO4J_USERNAME` / `NEO4J_PASSWORD`).
Prefer Neo4j in the cloud? `.env.example` has the **Neo4j Aura** settings, commented out.

```bash
docker compose ps             # are they running / healthy?
```

```bash
docker compose down           # stop them (data is kept)
```

## 5. Settings: `config.yaml` vs. `.env`

| File | Holds | Committed? | Example |
|---|---|---|---|
| `my_claude/config.yaml` | Settings that are safe to share | ✅ Yes | LLM `provider: openai`, `model: gpt-4o`, embedding model, index names |
| `.env` | **Secrets** | ❌ Never | `OPENAI_API_KEY`, `NEO4J_PASSWORD` |

To switch the LLM to Claude: in `config.yaml` set `llm.provider: anthropic` and a Claude model
name, and put `ANTHROPIC_API_KEY` in `.env`.

> ⚠️ `.env.example` sets `LANGSMITH_TRACING=true`. Leave it `false` until you add a
> `LANGSMITH_API_KEY`, or every call will try (and fail) to send traces.

## Poetry → uv (if you're following the tutor's commands)

| Tutor (Poetry) | Us (uv) |
|---|---|
| `poetry install` | `uv sync` |
| `poetry add <pkg>` | `uv add <pkg>` |
| `poetry run my_claude` | `uv run my_claude` |
| `source $(poetry -C <path> env info --path)/bin/activate`, then `my_claude` | `source <path>/capstone_project/.venv/bin/activate`, then `my_claude`, **or** `uv tool install --editable . --python 3.12` once, then `my_claude` anywhere |
