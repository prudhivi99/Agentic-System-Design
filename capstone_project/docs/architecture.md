# Architecture

> [← Capstone home](../README.md) · [Setup](setup.md) · [Roadmap](roadmap.md) · [Design decisions](decisions.md)

## In one sentence

**`my_claude` is a small Claude Code: it indexes the codebase in the folder you run it from,
and (as it grows) answers questions about that code and changes it.**

## The big picture

![my_claude architecture: chat loop on top of context, LLM and support components, with storage below](../../docs/assets/images/capstone/capstone-architecture.svg)

Three groups of components sit under the chat loop. Each group is something you learned in the
course:

| Group | Job | Course material |
|---|---|---|
| **1 · Context** | Find the right code for a question | RAG learning path, modules 01–05 |
| **2 · LLM** | Think, answer, and later use tools | Agentic AI pages |
| **3 · Support** | Settings, logs, and later tracing and evals | Setup, RAG Part D, course section 4 |

## Components

| File | What it does | Status |
|---|---|---|
| `my_claude/main.py` | The chat loop: reads commands (`/ask`, `/show_semantic_index`, `/exit`), builds the index on start | ✅ (`/ask` is a TODO) |
| `my_claude/context/indexers/code_parser.py` | Cuts files into chunks: code with **tree-sitter** (whole functions / classes), text files with a 50-line sliding window (10 lines overlap) | ✅ |
| `my_claude/context/indexers/semantic_chroma.py` | Embeds each chunk with OpenAI and saves it in **ChromaDB** with its file, name, type and lines | ✅ |
| `my_claude/llm/factory.py` | `get_llm()` / `get_embedder()`: builds the model named in `config.yaml` (OpenAI or Anthropic; OpenAI or HuggingFace embeddings) | ✅ |
| `my_claude/config.py` + `config.yaml` | Loads non-secret settings: `from my_claude.config import config` | ✅ |
| `my_claude/observability/logger.py` | `get_logger(__name__)`: our logs at DEBUG, noisy library logs hidden | ✅ |
| keyword index (Elasticsearch) | BM25 search for exact names and error messages | phase 3 |
| graph index (Neo4j) | Calls and imports between functions | phase 4 |
| retriever + RRF | Merges semantic + keyword (+ graph) results | phase 3 |
| agent + tools | Read files, grep, edit, run tests | phase 5 |
| memory | Chat history and summaries | phase 6 |

## Flow 1 · Start-up: indexing the codebase

![my_claude start-up: find files, cut into chunks, embed, store in ChromaDB](../../docs/assets/images/capstone/capstone-indexing.svg)

```
 run my_claude in a folder
      │
      ▼
 .chromadb/ already has chunks?  ── yes ──► load it, ready
      │ no
      ▼
 get_source_files()   every code / text file, skipping .venv, .git, node_modules, dist, build
      ▼
 parse_file()         code  → tree-sitter → one chunk per top-level function or class
                      text  → 50-line windows with 10 lines overlap
      ▼
 embed_query()        OpenAI text-embedding-3-small, one call per chunk
      ▼
 collection.upsert()  id = "file::name::start_line", plus metadata (source, name, type, lines)
```

Measured on `sample_project` (with the parser fix below): **13 files → 28 chunks** (27 classes,
1 function). The biggest chunk is the whole `TaskService` class, **4,543 characters**: the same
numbers as module 02, because both cut at top-level classes and functions.

> 🔧 **Fixed in this version:** tree-sitter gives positions in **bytes**, but the code sliced the
> Python **string** (characters). Any non-ASCII character before a chunk (like "—" in a
> docstring, which is 3 bytes) shifted every slice after it, so names came out as
> `'skService:\n'` instead of `TaskService`, and chunk text was cut in the wrong place. The
> parser now slices the bytes, then decodes. Every chunk now matches its file exactly.

### Why tree-sitter, not Python's `ast`?

Module 02 used Python's `ast`, which only reads Python. **tree-sitter** has grammars for many
languages, so one parser handles `.py`, `.js`, `.ts`, `.go`, `.java`, `.rs`… (see
`EXTENSION_TO_LANGUAGE` in `code_parser.py`). A coding agent has to work on any project.
Same idea as [Chunking code with AST](../../docs/concepts/01-rag/07-chunking-code-with-ast.md).

## Flow 2 · `/ask` (phase 2, to build next)

```mermaid
flowchart LR
    Q["/ask question"] --> E["embed the question<br/>(same OpenAI model)"]
    E --> S["ChromaDB: nearest<br/>chunks, top k"]
    S --> P["prompt =<br/>question + chunks<br/>+ file and lines"]
    P --> L["LLM (get_llm)"]
    L --> A["answer with<br/>file:line citations"]
```

This is the [RAG pipeline](../../docs/concepts/01-rag/README.md#the-whole-idea-on-one-page-the-rag-pipeline),
steps 5–9. Because each chunk stores `source` and `start_line`, the answer can cite exact
locations, like Claude Code does.

> ⚠️ We pass our **own** vectors (OpenAI) when indexing, but the collection is created without
> an embedding function, so ChromaDB falls back to its **default** model for anything it embeds
> itself. If you query with `query_texts=`, the question gets embedded with that *other* model and
> won't match (the vector sizes even differ). Instead, embed the question with the same embedder
> (`embedder.embed_query(question)`) and call `collection.query(query_embeddings=[…], n_results=k)`.

## Where things are stored

| What | Where | Lifetime |
|---|---|---|
| Chunk vectors + text | `.chromadb/` in the folder you run from | Until you delete the folder |
| Keyword index | Elasticsearch in Docker (`es_data` volume) | Until `docker compose down -v` |
| Code graph | Neo4j in Docker (`neo4j_data` volume) or Aura | Until `docker compose down -v` |
| Secrets | `capstone_project/.env` | Never committed |
| Settings | `my_claude/config.yaml` | Committed |
