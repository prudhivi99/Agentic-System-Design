# Setup and running

> [← Capstone home](../README.md) · New to uv? Read [uv for beginners](../../docs/setup/uv.md) first.

The capstone has **its own uv environment**, separate from the learning modules. Run every
command from **inside `capstone_project/`**.

## 1. First-time setup

```bash
cd capstone_project
```

```bash
cp .env.example .env          # then fill in the keys (OPENAI_API_KEY at least, + Qdrant below)
```

```bash
uv sync                       # installs Python 3.12 + packages into capstone_project/.venv
```

```bash
docker compose up -d          # starts Elasticsearch + Neo4j (Docker Desktop must be open)
```

> ⚠️ Set `NEO4J_PASSWORD` in `.env` (8+ characters) **before** the first `docker compose up`.
> Neo4j only sets the password once; to change it later: `docker compose down -v`.

> 💡 The code uses **Qdrant** (default) or ChromaDB right now. Neo4j is for phase 4 of the
> [roadmap](roadmap.md), and Elasticsearch isn't needed (Qdrant hybrid does BM25), so
> `docker compose up` can wait.

### Qdrant (the default vector store)

`config.yaml` has `vector_store.provider: qdrant`, so my_claude needs a Qdrant server. Pick one:

| Option | Steps | `.env` |
|---|---|---|
| **Qdrant Cloud** (free tier) | Sign up at <https://cloud.qdrant.io>, create a free cluster, copy its URL and an API key | `QDRANT_URL=https://….cloud.qdrant.io:6333` and `QDRANT_API_KEY=…` |
| **Docker on your laptop** | `docker run -p 6333:6333 qdrant/qdrant` (dashboard: <http://localhost:6333/dashboard>) | `QDRANT_URL=http://localhost:6333`, key empty |
| **No Qdrant** | In `config.yaml`, set `vector_store.provider: chroma` | nothing |

> ⚠️ With `provider: qdrant` and an empty `QDRANT_URL`, the client tries `localhost:6333` and
> start-up fails with a connection error.

> 💡 The **first** hybrid run downloads the small `Qdrant/bm25` model (from HuggingFace) for the
> BM25 vectors, so it needs internet once. ChromaDB vs. Qdrant, and semantic vs. hybrid:
> [Vector stores](vector-stores.md).

### MCP servers (GitHub, filesystem)

my_claude starts two MCP servers at start-up ([how it works](mcp.md)). They need:

| Need | Why | Check / set |
|---|---|---|
| **Node.js** | The servers run with `npx` | `node --version` |
| `GITHUB_TOKEN` in `.env` | The GitHub server logs in with it | A fine-grained token at <https://github.com/settings/tokens>, only the repos you need |
| Internet, the **first** time | `npx` downloads both servers (can take a minute) | Later starts are fast |

> ℹ️ If a server can't start (no Node.js, no internet), my_claude still starts: you'll see
> `WARNING … MCP server 'github' could not start, skipping its tools`, and the other tools work.
> To turn MCP off completely, empty the list in `my_claude/mcp_servers.json` (`"mcp_servers": {}`).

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
- **Each project gets its own index.** With ChromaDB, `.chromadb/` is made in the folder you run
  from (`persist_dir` is a relative path). With Qdrant, the collection name includes that
  folder's name and a hash of its path: `codebase_<folder>_<hash>_<mode>`.
- To remove the command: `uv tool uninstall my-claude`.

## 3. Commands inside the chat

| Command | What it does | Status |
|---|---|---|
| `/ask <question>` | Ask about the codebase: the agent searches and answers with file and line references | ✅ |
| `/show_index` | Show every chunk in the index (Chroma or Qdrant): file, name, lines, and the first 5 embedding numbers (not shown for hybrid) | ✅ |
| `/session` | Show the current session id (copy it to come back later) | ✅ |
| `/new_session` | Start a fresh conversation (empty memory) | ✅ |
| `/switch <session_id>` | Go back to an earlier conversation | ✅ |
| `/exit` or `/quit` | Quit. The session is kept: the next start continues it ([memory](memory.md)) | ✅ |

## 4. The stores

| Store | Finds code by | Runs where | Install needed? | Used yet? |
|---|---|---|---|---|
| Qdrant | meaning, exact words (BM25), or both | Qdrant Cloud, or Docker port 6333 | an account, or Docker | ✅ default |
| ChromaDB | meaning (vectors) | inside Python, saved to `.chromadb/` | No, it's a Python package | ✅ with `provider: chroma` |
| Elasticsearch | exact words (BM25) | Docker container, port 9200 | Docker | not needed (Qdrant hybrid) |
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
| `my_claude/config.yaml` | Settings that are safe to share | ✅ Yes | LLM `provider: openai`, `model: gpt-4o`, embedding model, `vector_store.provider`, `rag.mode`, `retrieval_mode` |
| `.env` | **Secrets** | ❌ Never | `OPENAI_API_KEY`, `QDRANT_URL`, `QDRANT_API_KEY`, `NEO4J_PASSWORD`, `GITHUB_TOKEN` |
| `my_claude/mcp_servers.json` | Which MCP servers to start; secrets only as `${…}` placeholders | ✅ Yes | `"env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"}` |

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
