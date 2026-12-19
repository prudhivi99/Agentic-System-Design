# Architecture

> [← Capstone home](../README.md) · [Code walkthrough](code-walkthrough.md) · [Setup](setup.md) · [Vector stores](vector-stores.md) · [Roadmap](roadmap.md) · [Design decisions](decisions.md)

## In one sentence

**`my_claude` is a small Claude Code: it indexes the codebase in the folder you run it from,
and (as it grows) answers questions about that code and changes it.**

## The whole system in one picture

> New to the code? Read the [code walkthrough](code-walkthrough.md) first: the same flow as two
> simple stages, file by file.

This is the whole my_claude in one animation. **Steps 1–6** happen **once**, when you start
my_claude. **Steps 7–14** happen on **every** `/ask`. The first frame shows every arrow with its
step numbers; then each step lights up the boxes it uses, and the dots at the bottom show where you
are.

![Animation of the whole my_claude flow. Start-up: 1 you type my_claude, 2 open the memory database, 3 cut the files into one chunk per function or class, 4 embed them and add BM25 counts into Qdrant, 5 start the MCP servers and build the agent with 48 tools, 6 pick the session and get ready. Every question: 7 you ask, 8 the question, history and 48 tools go to the LLM, 9 the LLM decides to call search_codebase, 10 the app runs the tool, 11 Qdrant's hybrid search returns the top 5 chunks, 12 the chunks go back to the LLM which decides if it has enough, 13 the answer is printed, 14 the conversation is saved to memory](../../docs/assets/images/capstone/capstone-flow-animated.gif)

*Loops every ~70 s. The question "what does auth service do?" and its answer are an example.*

Two words to keep in mind: the **LLM is the brain** (it decides what to do next, but can only
write text) and the **app is the hands** (it runs whatever tool the LLM asks for).

**At start-up (once):**

| Step | What happens | Code |
|---|---|---|
| 1 | You type `my_claude`; the chat loop starts | `main.py`: `run()` → `_run_async()` |
| 2 | Open **one** SQLite connection for the memory, kept for the whole run | `AsyncSqliteSaver.from_conn_string(...)` in `main.py` |
| 3 | Cut every file into chunks: **one per function or class** (tree-sitter); text files and code that can't be parsed get a sliding window of lines | `get_or_create_index()` → `indexers/code_parser.py` |
| 4 | Give each chunk a **meaning vector** (embedding) and **keyword counts** (BM25), and store them in Qdrant. **Skipped** if Qdrant already has chunks ([issue 1](roadmap.md#known-issues)) | `indexers/hybrid_qdrant.py` |
| 5 | Start the 2 MCP servers (once, they stay on) and build the agent **once**: LLM + 48 tools (8 ours, 26 GitHub, 14 filesystem) + memory + summarization | `build_agent()` in `agent/factory.py`, `get_mcp_tools()` in `mcp/mcp_client.py` |
| 6 | Pick the session id (the one in `.memory/current_session`, or a new one); print **✓ Ready** | `get_current_session()` in `memory/session.py` |

**On every `/ask`:**

| Step | What happens | Code |
|---|---|---|
| 7 | You type `/ask what does auth service do?` The question is **not** searched yet, and never chunked | `main.py` → `handle_query()` in `agent/orchestrator.py` |
| 8 | The agent sends the LLM: **the question + the chat history** (loaded from memory by `thread_id`) **+ the list of 48 tools**. The tool list goes on **every** LLM call | `agent.ainvoke(..., {"configurable": {"thread_id": ...}})` |
| 9 | **The LLM decides.** It replies with a tool call, e.g. `search_codebase("AuthService login")`, choosing the search words itself | the agent loop (`create_agent`) |
| 10 | **The app runs the tool.** The query gets a vector (same embedding model as step 4) and BM25 counts | `search_codebase` in `agent/tools.py` → `get_retriever()` |
| 11 | Qdrant searches by meaning and by keywords, merges the two lists with **RRF**, and returns the **top 5 chunks** (file, lines, name) | `retrieve(query, k=5)` in `retrievers/` |
| 12 | The chunks go back to the LLM. **Enough?** If not, it asks for another tool (back to step 9: search again, `read_file`, a GitHub tool…). If yes, it writes the answer | the agent loop |
| 13 | The answer comes back; `main.py` prints it as **Markdown** | `console.print(Markdown(answer))` |
| 14 | The question, tool calls and answer are **saved** to memory. Past 4,000 tokens, older messages become one summary and the last 6 are kept | the checkpointer + `SummarizationMiddleware` ([memory](memory.md)) |

Steps 9–12 are the **agent loop** ([agentic RAG](../../docs/concepts/02-agentic-ai/03-agentic-rag.md)):
the LLM decides *whether* to search, *what* to search for, and *how many times*. More detail: the
[code map](#code-map-which-file-calls-which) (which file imports which) and
[Flow 2](#flow-2--ask-answering-a-question) (the `/ask` steps as a timeline).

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
| `my_claude/main.py` | The chat loop: reads commands (`/ask`, `/show_index`, `/new_session`, `/switch`, `/session`, `/exit`), builds the index and picks the session on start, prints answers as Markdown. Opens the SQLite memory and the MCP sessions in one `async with`, so `/exit`, Ctrl+C and Ctrl+D all close them cleanly (no traceback) | ✅ |
| `my_claude/context/indexers/code_parser.py` | Cuts files into chunks: code with **tree-sitter** (whole functions / classes), text files with a 50-line sliding window (10 lines overlap) | ✅ |
| `my_claude/context/indexers/factory.py` | `get_indexer()` / `get_index_inspector()`: reads `config.yaml` and returns the Chroma, Qdrant or Qdrant-hybrid version ([how it picks](vector-stores.md#part-3--how-my_claude-picks-one-configyaml)) | ✅ |
| `my_claude/context/indexers/semantic_chroma.py` | Embeds each chunk with OpenAI and saves it in **ChromaDB** with its file, name, type and lines; `show_index()` | ✅ |
| `my_claude/context/indexers/semantic_qdrant.py` | Same chunks, saved in **Qdrant** with one dense vector each (`QdrantVectorStore.from_documents`, batches of 50) | ✅ |
| `my_claude/context/indexers/hybrid_qdrant.py` | Same chunks, saved in **Qdrant** with a dense vector **and** a sparse BM25 vector (`Qdrant/bm25`, IDF in Qdrant) | ✅ |
| `my_claude/context/qdrant_collection.py` | `collection_name(mode)`: `codebase_<folder>_<hash>_<mode>`, so projects and modes never share a Qdrant collection | ✅ |
| `my_claude/llm/factory.py` | `get_llm()` / `get_embedder()`: builds the model named in `config.yaml` (OpenAI or Anthropic; OpenAI or HuggingFace embeddings) | ✅ |
| `my_claude/config.py` + `config.yaml` | Loads non-secret settings: `from my_claude.config import config` | ✅ |
| `my_claude/observability/logger.py` | `get_logger(__name__)`: our logs at DEBUG, noisy library logs hidden | ✅ |
| `my_claude/context/retrievers/factory.py` | `get_retriever()`: returns the `retrieve()` that matches the indexer | ✅ |
| `my_claude/context/retrievers/semantic_chroma.py` | `retrieve(query, k=5)`: embeds the question with the **same** embedder and asks ChromaDB for the 5 nearest chunks (with file, name, lines, distance) | ✅ |
| `my_claude/context/retrievers/semantic_qdrant.py` | `retrieve(query, k=5)`: the 5 nearest chunks in Qdrant by meaning | ✅ |
| `my_claude/context/retrievers/hybrid_qdrant.py` | `retrieve(query, k=5)`: dense, sparse (BM25) or both merged with RRF inside Qdrant, per `retrieval_mode` | ✅ |
| `my_claude/agent/tools.py` | `@tool search_codebase(query)`: calls `get_retriever()(query, k=5)` and formats the chunks as `File: … (lines …)`, `Type: … — name`, `Code: …` for the LLM | ✅ |
| `my_claude/agent/factory.py` | `build_agent()`: `create_agent(llm, tools=[search_codebase + 6 file tools + 2 terminal tools], system_prompt=…, checkpointer=…, middleware=[summarization])`. The prompt says: always search first, cite files, functions and lines, say so if not found | ✅ |
| `my_claude/agent/orchestrator.py` | `handle_query(question, thread_id)`: builds the agent, runs it with `{"configurable": {"thread_id": ...}}`, returns the final message's text | ✅ |
| `my_claude/tools/filesystem_tools.py` | `@tool`s `read_file`, `write_file`, `append_file`, `delete_file`, `list_directory`, `file_exists`: errors come back as text ([tools](tools.md)) | ✅ |
| `my_claude/tools/terminal_tools.py` | `@tool`s `run_command`, `run_in_directory`: a shell command, 30 s timeout, small blocklist ([tools](tools.md)) | ✅ |
| `my_claude/mcp_servers.json` | The MCP servers to start (GitHub, filesystem), with `${GITHUB_TOKEN}` / `${CWD}` placeholders ([MCP](mcp.md)) | ✅ |
| `my_claude/mcp/mcp_config.py` | `load_mcp_configs()`: reads the JSON, fills `${…}` from `.env` (`${CWD}` = start folder) | ✅ |
| `my_claude/mcp/mcp_client.py` | `get_mcp_tools(stack)`: opens **one session per server** with `client.session(name)` and keeps it on the `AsyncExitStack` from `main.py`, so each server starts once; `load_mcp_tools(..., tool_name_prefix=True)` returns their 40 tools as LangChain tools. A server that can't start is skipped with a warning ([why](mcp.md#4-why-the-servers-keep-running)) | ✅ |
| `my_claude/memory/short_term.py` | `get_checkpointer()`: a LangGraph `SqliteSaver` on `.memory/memory.db`; saves every message of each thread. `get_summarization_middleware()`: over `summarize_at_tokens`, older messages become one summary ([memory](memory.md)) | ✅ |
| `my_claude/memory/session.py` | `get_current_session()`, `new_session()`, `switch_session()`: the `thread_id` (a `uuid4`) kept in `.memory/current_session` | ✅ |
| graph index (Neo4j) | Calls and imports between functions | phase 4 |
| keyword index (Elasticsearch) | Not needed for now: Qdrant hybrid does BM25 + RRF ([why](vector-stores.md#why-do-we-need-a-second-vector-store)) | dropped for now |
| more tools + guardrails | grep, edit part of a file; ask before writing, deleting or running commands | phase 5 |
| memory: preferences | Remember the user across sessions (long-term memory) | phase 6 |

## Code map: which file calls which

New to the code? Start here. There are **two paths**: the *write* path builds the index once at
start-up, and the *read* path answers every `/ask`. Both use the **same embedder** from
`llm/factory.py`, which is why a question and a chunk can be compared at all.

![Code map: main.py starts the write path (indexer factory, chosen indexer, into Qdrant or ChromaDB) and the read path (orchestrator, agent factory, search tool, chosen retriever)](../../docs/assets/images/capstone/capstone-code-map.svg)

`<store>` is `semantic_chroma`, `semantic_qdrant` or `hybrid_qdrant`. The two `factory.py`
files pick it from `config.yaml`, so the indexer and the retriever always match. ChromaDB vs.
Qdrant, and semantic vs. hybrid, are explained in [Vector stores](vector-stores.md).

| Folder | Path | Job |
|---|---|---|
| `context/indexers/` | write | Turn files into chunks and store them (`factory.py` picks the store) |
| `context/retrievers/` | read | Find the chunks that match a question (`factory.py` picks the store) |
| `agent/` | read | The LLM + its tools, and the entry point `handle_query()` |
| `llm/` | both | Build the LLM and the embedder from `config.yaml` |

## Flow 1 · Start-up: indexing the codebase

![my_claude start-up: find files, cut into chunks, embed, store in ChromaDB](../../docs/assets/images/capstone/capstone-indexing.svg)

The diagram and the steps below show the ChromaDB version. The Qdrant indexers do the same
steps 1–2; then `QdrantVectorStore.from_documents()` embeds the chunks in **batches of 50** and
stores them (hybrid also adds a BM25 vector per chunk).

```
 run my_claude in a folder
      │
      ▼
 get_indexer()        config.yaml → semantic_chroma, semantic_qdrant or hybrid_qdrant
      ▼
 index already has chunks?  ── yes ──► load it, ready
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

## Flow 2 · `/ask`: answering a question

![The /ask flow in 9 steps across you, main.py, agent, LLM and the retriever with the vector store](../../docs/assets/images/capstone/capstone-ask-flow.svg)

1. You type `/ask What is the task limit for a free user?`
2. `main.py` calls `handle_query(question)` (`agent/orchestrator.py`).
3. The agent sends the question, the chat history **and the tool list** (all 48 tools, see [Tools](tools.md) and [MCP](mcp.md)) to the LLM.
4. The LLM replies: *"call `search_codebase` with these words"*. It chooses the search words itself.
5. The tool calls `retrieve(query, k=5)` (from `get_retriever()`): embed the words with the same
   embedder, ask the vector store for the top 5 chunks. With hybrid Qdrant (the default) that's
   two searches, by meaning and by BM25, merged with RRF ([details](vector-stores.md#b--how-a-question-is-searched)).
6. The tool returns those 5 chunks as text, each with **file, line range, type and name**.
7. The agent passes them back to the LLM.
8. The LLM writes the answer, citing files, functions and lines (the system prompt asks for this).
9. `main.py` prints it as **Markdown**: code blocks, bold and lists render properly.

Steps 3–7 can **repeat**: if the first results aren't enough, the LLM searches again with
different words. That's [agentic RAG](../../docs/concepts/02-agentic-ai/03-agentic-rag.md): the
LLM decides *when* and *what* to search. The whole flow is the
[RAG pipeline](../../docs/concepts/01-rag/README.md#the-whole-idea-on-one-page-the-rag-pipeline),
steps 5–9, run by an agent.

> ✅ **Same embedder for indexing and searching.** We pass our **own** vectors (OpenAI) when
> indexing, and the collection has no embedding function, so ChromaDB would use its *default*
> model for anything it embeds itself. `retrieve()` correctly embeds the question with our
> embedder and queries with `query_embeddings=[…]`, not `query_texts=`.

> 🔧 **Fixed in this version:** `main.py` printed the answer with `console.print(answer)`. Rich
> treats `[word]` as a formatting tag, so code in answers silently lost parts
> (`[c for c in items]` disappeared) and text like `[/ask]` crashed with a `MarkupError`. Answers
> are now printed with `Markdown(answer)`.

### Tested without an API key

**Qdrant (this version):** all five setups (Chroma; Qdrant semantic; Qdrant hybrid with
`retrieval_mode` dense, sparse and hybrid) were run through the real `main.get_or_create_index()`,
`/show_semantic_index` and `search_codebase`, with an in-memory Qdrant and stand-in models. Each
stored **28 chunks**, a second start reused the index instead of re-indexing, and the tool
returned results in every mode. Rankings per mode: [Vector stores](vector-stores.md#with-vs-without-hybrid-in-our-test).

**ChromaDB (previous version):**

Using the real indexer, retriever and tool, with a fake word-hashing embedder in place of OpenAI:
`sample_project` indexed into **28 chunks**; `search_codebase("check_task_limit billing plan limit")`
returned **5 chunks** (first: `billing.py`, lines 32–59, `BillingService`), about **8,700 characters**
handed to the LLM. `build_agent()` builds the usual `model ⇄ tools` loop.

## Where things are stored

| What | Where | Lifetime |
|---|---|---|
| Chunk vectors + text (`provider: chroma`) | `.chromadb/` in the folder you run from | Until you delete the folder |
| Chunk vectors + text, + BM25 vectors in hybrid (`provider: qdrant`, default) | Qdrant server (`QDRANT_URL`): collection `codebase_<folder>_<hash>_<mode>` | Until you delete the collection |
| Keyword index | Elasticsearch in Docker (`es_data` volume): not used, Qdrant hybrid does BM25 | Until `docker compose down -v` |
| Code graph | Neo4j in Docker (`neo4j_data` volume) or Aura | Until `docker compose down -v` |
| Secrets | `capstone_project/.env` | Never committed |
| Settings | `my_claude/config.yaml` | Committed |
