# Roadmap

> [← Capstone home](../README.md) · [Architecture](architecture.md) · Course roadmap: [all 5 sections](../../docs/course-roadmap.md)

## The plan: one phase per course topic

![Seven build phases: index the code, ask with RAG and hybrid search (done), code graph (next), agent and tools, memory, evals and tracing](../../docs/assets/images/capstone/capstone-roadmap.svg)

Each phase adds **one** capability, using what the matching module taught you. Tick the boxes as
you go.

### Phase 1 · Index the code ✅ (one fix left)

- [x] Find source files, skip `.venv`, `.git`, `node_modules`…
- [x] Chunk code with tree-sitter (whole functions / classes), text with a sliding window
- [x] Embed with OpenAI and store in ChromaDB with file, name, type and lines
- [x] `/show_index` (was `/show_semantic_index`) to look inside
- [ ] **Re-index when the code changes** (today, an existing index is reused even if files changed)

📚 Learned in: [modules 01–02](../../modules/README.md), [chunking](../../docs/concepts/01-rag/02-chunking.md), [AST chunking](../../docs/concepts/01-rag/07-chunking-code-with-ast.md)

### Phase 2 · `/ask` with RAG ✅

- [x] Embed the question, query ChromaDB (top 5): `retrievers/semantic_chroma.py`
- [x] Give it to an agent as a tool: `agent/tools.py`, `agent/factory.py`, `agent/orchestrator.py`
- [x] Answer with file, function and line references (system prompt + chunk metadata)
- [x] Say "not found" instead of guessing (system prompt)
- [x] Print answers as Markdown
- [ ] Check it on real questions (try T1–T10 against `sample_project`)

📚 Learned in: [module 01](../../modules/01-rag/README.md), [the RAG pipeline](../../docs/concepts/01-rag/README.md#the-whole-idea-on-one-page-the-rag-pipeline)

### Phase 3 · Hybrid search ✅

Built with **Qdrant** instead of Elasticsearch: one collection holds a dense and a BM25 vector
per chunk, and Qdrant merges the two searches with RRF ([why, and how it works](vector-stores.md)).

- [x] Store a BM25 (sparse) vector per chunk: `indexers/hybrid_qdrant.py` (`Qdrant/bm25`, IDF in Qdrant)
- [x] Search both, merge with RRF: `retrievers/hybrid_qdrant.py` (`retrieval_mode: hybrid`)
- [x] Switch store and mode in `config.yaml`: `indexers/factory.py`, `retrievers/factory.py`
- [x] One Qdrant collection per project + mode: `context/qdrant_collection.py`
- [ ] Compare dense vs. sparse vs. hybrid on real questions (T1–T10) with the real models

📚 Learned in: [modules 03–04](../../modules/README.md), [Hybrid RAG](../../docs/concepts/01-rag/10-hybrid-rag.md)

### Phase 4 · Code graph ← next

- [ ] Extract calls / imports into Neo4j (from tree-sitter, or with an LLM)
- [ ] Answer "who calls X?" and "what does X trigger?"

📚 Learned in: [module 05](../../modules/05-graphrag/README.md), [Graph RAG](../../docs/concepts/03-graph-rag/README.md)

### Phase 5 · Agent + tools

- [x] Tools: read / write / append / delete a file, list a folder, check a path, run a shell command (`tools/filesystem_tools.py`, `tools/terminal_tools.py`): [why and how](tools.md)
- [x] MCP servers as tools (`mcp/`, `mcp_servers.json`): GitHub and filesystem, names prefixed `github_…` / `filesystem_…`: [how it works](mcp.md)
- [ ] Tools still missing: grep, edit part of a file (today `write_file` replaces the whole file)
- [ ] Let the agent choose a search (semantic / keyword / graph) per question
- [ ] Guardrails: step limits, ask before editing

📚 Learned in: [Agentic AI](../../docs/concepts/02-agentic-ai/README.md), [module 04's call limits](../../modules/04-hybridrag/README.md)

### Phase 6 · Memory

- [x] Remember the conversation (SQLite checkpointer, one `thread_id` per session; `/new_session`, `/switch`, `/session`): [how it works](memory.md)
- [x] Summarize long chats (`SummarizationMiddleware` in `memory/short_term.py`, settings in `config.yaml`)
- [ ] Remember user preferences across sessions (long-term memory)

📚 Learned in: [Context engineering](../../docs/concepts/04-context-engineering/README.md)

### Phase 7 · Evals + tracing

- [ ] A golden dataset of questions about a test repo (start with T1–T10)
- [ ] Recall@K, MRR, faithfulness after every change; LangSmith tracing

📚 Learned in: [RAG Part D](../../docs/concepts/01-rag/12-why-evaluation-metrics.md), course section 4

## Known issues

Found in code reviews and while testing.

| # | Issue | Why it matters | Suggested fix |
|---|---|---|---|
| 1 | The index is never refreshed: if `.chromadb/` or the Qdrant collection has chunks, it's loaded as is | Edited or deleted files keep their old chunks | A `/index` command that rebuilds; or compare file modification times |
| 2 | ChromaDB only: one embedding API call **per chunk** (`embed_query` in a loop). The Qdrant indexers already batch (50 per call) | Slow and costly for big repos | `embedder.embed_documents([...])` in batches, then one `upsert` per batch |
| 3 | Whole classes are one chunk (e.g. `TaskService`, 4,543 chars) | Blurry matching; big prompts | Split large classes into one chunk per method, with a "file · class" header ([page 7](../../docs/concepts/01-rag/07-chunking-code-with-ast.md#how-to-improve-it)) |
| 4 | Top-level constants and decorators aren't in any chunk (e.g. `TASK_LIMITS`, `@dataclass`) | Questions about them can't be answered (like test T1) | A "rest of the file" chunk; start chunks at the first decorator |
| 5 | `.env.example` has `LANGSMITH_TRACING=true` with an empty key | Failed tracing calls | Default to `false` until the key is set |
| 6 | `tree-sitter-languages` is no longer maintained (needs Python 3.12 and `tree-sitter<0.22`, shows a `FutureWarning`) | Upgrades will get harder | Later: switch to `tree-sitter-language-pack` |
| 7 | Small clean-ups: unused imports (`Language`, `Parser`, `get_language` in `code_parser.py`; `ChatPromptTemplate`, `MessagesPlaceholder` in `agent/factory.py`), `get_embedder()` built twice, mixed 1/2/3/4-space indentation | Readability | Tidy when touching those files |
| 9 | A new agent, LLM client, database client and embedder (and, for hybrid, the BM25 model) are built on **every** question. Since short-term memory, this also opens a **new SQLite connection** to `.memory/memory.db` on every `/ask` and never closes it | A little slower per question; open connections pile up in a long session | Build the agent (and its checkpointer) once in `initialize()` and reuse it |
| 10 | No limits on the agent loop | It could keep searching on a hard question | Add `ModelCallLimitMiddleware` / `ToolCallLimitMiddleware`, as in [module 04](../../modules/04-hybridrag/README.md) |
| 11 | Each search returns 5 **whole** chunks; big classes make it large (~8,700 characters in our test, more with several searches) | Tokens and cost per question | Smaller chunks (issue 3), or trim long chunks in the tool |
| 12 | The `distance` field means three different things: cosine distance in Chroma (lower = better), similarity in Qdrant dense (higher = better), an RRF score in hybrid | Easy to misread in logs; can't set one "good enough" cut-off | Rename it `score` and note per store which way is better; compare ranks, not scores |
| 13 | `show_index()` in the Qdrant indexers reads at most 1,000 points (`scroll(limit=1000)`) | Big repos look cut off in `/show_semantic_index` | Loop with the `next_page_offset` that `scroll()` returns |
| 14 | Old Qdrant collections are never deleted (one per project folder + mode) | The free cloud tier fills up over time | A `/drop_index` command, or delete them in the Qdrant dashboard |
| 15 | The first hybrid run downloads `Qdrant/bm25` from HuggingFace | Fails offline or behind a strict firewall | Run once with internet; the model is cached after that |
| 17 | `/switch <id>` doesn't check the id exists in `memory.db` | A typo quietly starts an **empty** conversation under the wrong id, and saves it as the current session | Look the id up first (e.g. `checkpointer.get_tuple(...)`); if it's not there, print an error and keep the current session |
| 18 | `.memory/` (and so the session) is per project folder, made in the folder you run from, like `.chromadb/` | Running from a sub-folder starts a different memory; sessions can't move between projects | Fine for now (each project has its own chat); document it, or resolve the path from the repo root |
| 19 | The new `main.py` dropped the `Vector store: qdrant / hybrid` start-up line, renamed `/show_semantic_index` to `/show_index`, and the help text no longer lists `/exit` | You can't see which store/mode is running | Put the start-up line back; add `/exit` to the help (the docs now say `/show_index`) |
| 20 | `get_session_history()` in `memory/short_term.py` isn't called anywhere yet, and it labels every message that isn't `human` as `"assistant"` (so tool results with whole code chunks look like answers) | Dead code today; wrong roles if it's used later (e.g. a `/history` command) | Skip `tool` messages (or label them `"tool"`), and wire it in when a history command is added |
| 21 | The summary is written by the same model as the answers (`gpt-4o`), one extra LLM call each time it runs | Higher cost per summary than needed | Give `SummarizationMiddleware` a cheaper model, e.g. `gpt-4o-mini` (a `summary_model` setting in `config.yaml`) |
| 22 | **The agent can delete files, overwrite files and run any shell command without asking you.** `delete_file`, `write_file` and `run_command` run as soon as the LLM decides to | One wrong guess (or a prompt injection hidden in a file it reads) can delete or overwrite real work | Phase 5 guardrail: ask before any write, delete or command (LangChain's `HumanInTheLoopMiddleware`), at least for `delete_file`, `write_file`, `run_command`, `run_in_directory` |
| 23 | The command blocklist is easy to get around: it matches exact text. Checked: `rm -rf /` is blocked, but `rm -rf ~`, `rm -fr /`, `rm  -rf /` (two spaces), `git reset --hard` and `curl … \| sh` are not | Gives a false feeling of safety | Don't rely on a blocklist: ask before running commands (issue 22), or allow only a short list of safe commands (`ls`, `cat`, `pytest`, `git status`…) |
| 24 | File tools accept any path on the computer, not only the project folder | The agent can read secrets (`~/.ssh`, other projects' `.env`) or write outside the project | Resolve the path and refuse anything outside the folder `my_claude` was started in |
| 25 | The system prompt only talks about `search_codebase`; it doesn't say when to use the other 8 tools, or to be careful with them | The model picks tools only from their one-line docstrings | Add a short tool guide to `SYSTEM_PROMPT` (read before you edit, never delete unless asked, show the command before running it) |
| 26 | **Two sets of file tools**: ours (`read_file`, `write_file`, `append_file`, `list_directory`) and the filesystem MCP server's (`filesystem_read_file`, …), 48 tools in all (8 ours + 26 GitHub + 14 filesystem, counted with `get_mcp_tools()`). Same jobs, different argument names (`directory` vs. `path`) | Seen in a test: the model called `filesystem_list_directory` with our argument `directory`, got "Input validation error", and gave up | Keep only one set: remove the `filesystem` server from `mcp_servers.json`, **or** remove our file tools from `agent/factory.py` |
| 27 | `GITHUB_TOKEN` is not set in `.env` | The GitHub server starts, but every `github_…` call will fail with an auth error | Create a fine-grained token with access to only the repos you need, and put it in `.env` |
| 28 | `@modelcontextprotocol/server-github` (npm) is archived: "unmaintained; no security guarantees" | No fixes in future | Later: GitHub's own server (`github/github-mcp-server`) |
| 29 | The GitHub MCP tools can create repos, push files, open and **merge** pull requests, with no confirmation (like issue 22) | One wrong call changes real GitHub repos | Ask before any `github_` write (`HumanInTheLoopMiddleware`), or load only the read tools |
| 30 | Warning on every Qdrant start: `Qdrant client version 1.15.1 is incompatible with server version 1.20.3`. `langchain-qdrant` 1.2.0 (the newest) requires `qdrant-client<1.16`, so it can't be upgraded | Looks like an error but isn't: indexing and search work (tested) | Ignore it; or hide just this warning with `warnings.filterwarnings("ignore", message="Qdrant client version")` in `main.py`; upgrade when `langchain-qdrant` allows a newer client |
| 31 | Indexing is silent after that warning: embedding and uploading all chunks (202 for `capstone_project`) takes a while with no progress line, and the DEBUG lines (one per chunk) bury everything else | Looks stuck; stopping it with Ctrl+C leaves an **empty** collection (seen: `codebase_capstone_project_…` with 0 chunks). The next run re-indexes it, so no harm done | Print "Embedding and uploading N chunks…" before the upload and "done" after; a `log_level` setting in `config.yaml` (INFO by default) to hide the per-chunk DEBUG lines |
| 32 | The descriptions of all 48 tools are sent on **every** LLM call: 29,122 characters, about 7,300 tokens (GitHub's 26 tools alone ~4,500) | Each call costs more than the whole summarized chat history (~3,000 tokens); more tools also means more wrong choices | Load only what this agent needs: drop the `filesystem` server (issue 26), or keep only the GitHub tools you use (e.g. the read-only ones) ([details](mcp.md#8-the-price-of-40-extra-tools)) |

**Already fixed:**

| Issue | Fix |
|---|---|
| If one MCP server couldn't start (was issue 33), my_claude didn't start at all (seen as `McpError: Connection closed` while `npx` was downloading) | `get_mcp_tools()` starts each server in its own `try`; a broken one is logged as a WARNING and skipped, the rest still work |
| **A new MCP server process started on every tool call** (`client.get_tools()` makes a fresh session per call, its docstring says so). Seen in the log: `GitHub MCP Server running on stdio` printed again during a question | One session per server, opened at start-up with `client.session(name)` and kept open in an `AsyncExitStack` until you exit ([why](mcp.md#4-why-the-servers-keep-running)) |
| Ctrl+C printed a long `KeyboardInterrupt` / `CancelledError` traceback | Ctrl+C (or Ctrl+D) at the prompt prints `Goodbye!`; Ctrl+C during an answer prints `Stopped. Goodbye!`. Memory and MCP servers are closed cleanly either way |
| Summarization started late (was issue 16): `keep_last_messages: 20` with a 4,000-token trigger kept ~12,800 tokens and only summarized from question 6 | `keep_last_messages: 6`: summary from question 2, history ~3,000 tokens ([why](memory.md#5-summarizing-long-chats-why-summarizationmiddleware)) |
| Chunk names and text were shifted when a file had non-ASCII characters (`'skService:\n'` instead of `TaskService`) | Slice tree-sitter's **byte** offsets on the bytes, then decode ([details](architecture.md#flow-1--start-up-indexing-the-codebase)) |
| The "unknown command" help listed `ask <question>` and `show_semantic_index` without the `/` | Help text now matches: `/ask`, `/show_semantic_index`, `/exit` |
| Answers printed with `console.print(text)`: Rich read `[word]` as markup, so code vanished (`[c for c in items]`) or crashed (`[/ask]` → `MarkupError`) | Print with `Markdown(text)` |
| Unreachable `return response["output"]` in `orchestrator.py` | Removed |
| `main.py` and `agent/tools.py` imported `semantic_chroma` directly, so the new factories (and `provider: qdrant`) were never used | `main.py` uses `get_indexer()` / `get_index_inspector()`; the tool uses `get_retriever()` |
| Hybrid collection created without the IDF modifier: BM25 without the "rare words count more" half | `sparse_vector_params={"modifier": models.Modifier.IDF}` |
| **No memory between questions** (was issue 8): each `/ask` started an empty message list | SQLite checkpointer (`memory/short_term.py`) + one `thread_id` per session (`memory/session.py`) |
| Short-term memory code imported `educosys_claude` (course name), and `langgraph-checkpoint-sqlite` wasn't installed | Imports → `my_claude`; `uv add langgraph-checkpoint-sqlite`; `.memory/` added to `.gitignore` |
| **Memory grew forever** (every message sent on every `/ask`) | `SummarizationMiddleware`: old messages become one summary message (see issue 16 for its settings) |
| Summarization code imported `educosys_claude` | Imports → `my_claude` |
| `filesystem` MCP tools had the same names as ours (`read_file`, `write_file`, `append_file`, `list_directory`); the MCP ones silently replaced ours | `MultiServerMCPClient(..., tool_name_prefix=True)`: MCP tools are now `filesystem_read_file`, `github_create_issue`, … |
| `${CWD}` in `mcp_servers.json` became "" (the shell sets `PWD`, not `CWD`), so the filesystem server got no folder | `mcp_config.py` turns `${CWD}` into the folder `my_claude` was started in |
| Agent, LLM and SQLite connection were rebuilt on every `/ask` (part of issue 9) | Agent built once in `initialize()`; one `AsyncSqliteSaver` connection, closed on exit |
| Tools code imported `educosys_claude`, and the new `agent/factory.py` dropped the summarization middleware | Imports → `my_claude`; `middleware=[get_summarization_middleware()]` put back |
| `.env.example` had no `QDRANT_URL` / `QDRANT_API_KEY`; a `config.yaml` comment said Chroma names get the Qdrant suffix | Added the keys; comment corrected |
