# Design decisions

> [← Capstone home](../README.md) · [Architecture](architecture.md)

Why each piece was chosen. Each row: what we decided, what else was possible, and why. When you
change your mind, add a new row instead of deleting the old one; the history is useful.

| # | Decision | Options considered | Chosen | Why |
|---|---|---|---|---|
| 1 | How to cut code into chunks | Characters (module 01), Python `ast` (module 02), tree-sitter | **tree-sitter** | Whole functions / classes like `ast`, but for many languages, not only Python |
| 2 | Vector store | Chroma, FAISS, Qdrant, pgvector | **ChromaDB** (embedded) | Runs inside Python, nothing to install, saves to a folder; same as the modules |
| 3 | Keyword search | `rank_bm25` (module 03), Elasticsearch | **Elasticsearch** | A real search engine: BM25 by default, persistent, scales beyond one script |
| 4 | Graph store | NetworkX (module 05), Neo4j | **Neo4j** (Docker or Aura) | Persistent, Cypher queries, visual browser |
| 5 | Embeddings | MiniLM (local, modules), OpenAI | **OpenAI `text-embedding-3-small`** | No PyTorch download; a strong general-purpose model. Can switch to HuggingFace in `config.yaml` |
| 6 | LLM | OpenAI only, Anthropic only, either | **Either, via `llm/factory.py`** | Change provider in `config.yaml`, no code change |
| 7 | Settings | All in `.env`, all in code, split | **`config.yaml` + `.env`** | Safe settings are committed; secrets never are |
| 8 | How to run it | `uv run` only, installed command | **Both** (`uv tool install --editable`) | A coding agent must work inside *other* projects, like `claude` |
| 9 | Where the index lives | One global index, one per project | **`.chromadb/` in the folder you run from** | Each project gets its own index automatically |
| 10 | Logging | `print`, `logging` | **`logging` via `get_logger()`** | Our logs at DEBUG, library noise hidden; ready for tracing later |
| 11 | Python version | 3.13, 3.12 | **3.12** | `tree-sitter-languages` has no wheels for newer versions |
| 12 | How `/ask` uses retrieval | Fixed chain (always search once), agent with a search tool | **Agent + `search_codebase` tool** | The LLM writes its own search words and can search again; easy to add more tools later (phase 5) |
| 13 | Folder layout | One `rag.py`, split by job | **`indexers/` (write) vs. `retrievers/` (read) vs. `agent/`** | Each part can change on its own: e.g. add an Elasticsearch indexer + retriever without touching the agent |
| 14 | Chunks per search | 3, 5, 10 | **k = 5** | Same default as module 01; whole classes are big, so more would cost a lot of tokens |
| 15 | How answers are shown | Plain `print`, Rich markup, Rich Markdown | **`rich.markdown.Markdown`** | LLM answers are Markdown; markup mode broke on `[…]` in code |
| 16 | Vector store (revisits 2) | Chroma only, Qdrant only, both | **Both, Qdrant by default** | Qdrant can store dense + sparse vectors and do hybrid search; Chroma stays for offline use with no setup ([compare](vector-stores.md#part-1--chromadb-vs-qdrant)) |
| 17 | Keyword search (revisits 3) | Elasticsearch + our own RRF, Qdrant sparse vectors | **Qdrant `Qdrant/bm25` sparse vectors, RRF inside Qdrant** | One database and one indexer instead of two; both vectors live in one point, so they can't get out of sync |
| 18 | How to switch stores | `if` statements in `main.py` and the tool, a factory | **`indexers/factory.py` + `retrievers/factory.py`, read from `config.yaml`** | The agent and `main.py` don't change when a store is added (same idea as `llm/factory.py`) |
| 19 | Qdrant collection names | One `codebase` collection, one per project, one per project + mode | **`codebase_<folder>_<hash>_<mode>`** | Qdrant is one shared server: projects must not mix, and a hybrid search on a semantic collection crashes |
| 20 | What the hybrid collection stores | Only the vectors for the chosen `retrieval_mode`, always both | **Always dense + sparse** | `retrieval_mode` (dense / sparse / hybrid) can change without re-indexing |
| 21 | BM25 IDF | Model only (TF), IDF modifier in Qdrant | **`modifier: IDF` on the sparse vectors** | `Qdrant/bm25` only counts words; without IDF, `self` weighs as much as `AuthError` |
| 22 | Where chat memory is stored | `InMemorySaver` (RAM), SQLite, Postgres | **`SqliteSaver` on `.memory/memory.db`** | Survives restarts; no server to run; and the agent is rebuilt on every `/ask`, so RAM memory would be lost each time ([memory](memory.md)) |
| 23 | Which conversation is "this one" | One fixed `thread_id`, a new one per start, one kept in a file | **A `uuid4` session id in `.memory/current_session`**, with `/new_session`, `/switch`, `/session` | A restart continues the chat; you can still start fresh or go back to an old one |
| 24 | Long chats | Keep everything, delete old messages (sliding window), summarize old ones | **`SummarizationMiddleware`: over 4,000 tokens, old messages → one summary** | Keeps cost and size down but still remembers what the chat was about; tool results are big (5 chunks), so history grows ~2,540 tokens per question ([why](memory.md#5-summarizing-long-chats-why-summarizationmiddleware)) |
| 25 | Which tools the agent gets | Search only; search + read; search + files + terminal | **Search + 6 file tools + 2 terminal tools** | A coding agent must see exact files, change them and run checks, not only search; the risky ones still need an ask-first guardrail ([why](tools.md)) |
| 26 | GitHub and filesystem access | Write our own tools, MCP servers | **MCP servers via `langchain-mcp-adapters` (`MultiServerMCPClient`, stdio, started with `npx`)** | 40 ready-made tools with 0 lines of GitHub code; any MCP server can be added in `mcp_servers.json` ([MCP](mcp.md)) |
| 27 | Sync or async | Keep sync, go async | **Async** (`build_agent`, `ainvoke`, `AsyncSqliteSaver`, `asyncio.run`) | The MCP adapter is async-only; the agent is also built once at start-up instead of per `/ask` |
| 28 | How long an MCP server lives | `client.get_tools()` (a new session, so a new server program, per tool call), one session per server for the whole run | **One session per server** (`client.session(name)` on an `AsyncExitStack` opened in `main.py`), each server in its own `try` | Each server starts once, not on every tool call; servers can keep state; one broken server no longer stops my_claude; the stack stops them all on exit or Ctrl+C ([MCP](mcp.md#4-why-the-servers-keep-running)) |

✍️ TODO: add your own rows as you build phases 2–7 (for example: top k, how to merge results,
which tools the agent gets, how memory is stored).
