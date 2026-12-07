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

✍️ TODO: add your own rows as you build phases 2–7 (for example: top k, how to merge results,
which tools the agent gets, how memory is stored).
