# MCP in my_claude: plug in tools that other people wrote

> ⏱ 20 min · Prerequisites: [Tools](tools.md) (our own tools) and the theory page
> [MCP](../../docs/concepts/02-agentic-ai/05-mcp.md) (host, client, server) and
> [MCP transports](../../docs/concepts/02-agentic-ai/06-mcp-transports.md) (stdio vs. HTTP, local vs. remote) ·
> Files: `mcp_servers.json`, `mcp/mcp_config.py`, `mcp/mcp_client.py`, `agent/factory.py`, `main.py`

## In one sentence

**At start-up, my_claude starts two ready-made MCP servers (GitHub and filesystem), asks each one
"what tools do you have?", and adds their 40 tools to the agent's own 8, so the LLM can use them
like any other tool.**

## Why do we need it?

In [Tools](tools.md) we **wrote** every tool ourselves: `read_file`, `run_command`… That's fine
for 8 small tools. Now imagine you want the agent to work with **GitHub**: list issues, open a
pull request, read a file from another repo. Writing that yourself means learning the GitHub API,
handling login tokens, pages of results, errors… for **26** different actions.

Someone already did all that work, and packaged it as an **MCP server**. MCP is the standard
plug (like USB-C, see the [theory page](../../docs/concepts/02-agentic-ai/05-mcp.md)), so my_claude
can plug it in without knowing how it works inside.

| | Write the tools yourself | Plug in an MCP server |
|---|---|---|
| Code you write for GitHub | Hundreds of lines | **0 lines**: one entry in `mcp_servers.json` |
| Tools you get | Only what you wrote | 26, written and tested by others |
| Add another service (Slack, a database…) | Write it all again | Add one more entry to the JSON |
| You control every detail | ✅ | ❌ (you get what the server offers) |

> 📱 **Analogy:** your phone doesn't build its own maps or music player. You install an app.
> An MCP server is an "app" for the agent, and `mcp_servers.json` is the list of installed apps.

## How it works

### 1. The big picture

![my_claude is the host: its LLM sees 48 tools (8 ours, 26 GitHub, 14 filesystem); a MultiServerMCPClient talks through stdio pipes to two server programs on your laptop; GitHub's calls github.com with your token, the filesystem server can only touch the project folder](../../docs/assets/images/capstone/capstone-mcp-big-picture.svg)

Three things to notice:

1. The servers are **separate programs** on your laptop (started with `npx`, so you need
   **Node.js**). my_claude talks to each one through a **pipe** (the *stdio* transport). Both are
   **local** servers; why, and when you'd use a remote one instead: [MCP transports](../../docs/concepts/02-agentic-ai/06-mcp-transports.md).
2. There is **one client per server**, inside my_claude. `MultiServerMCPClient` holds both.
3. The LLM just sees a longer list of tools. It doesn't know or care which ones are MCP.

### 2. Watch it happen

The animation shows **start-up** (steps 1–7, once) and then **one `/ask`** that uses a GitHub
tool (steps 8–12):

![Animation: my_claude reads mcp_servers.json, fills the placeholders, starts two MCP servers, says hello, asks tools/list, gets 26 and 14 tools, prefixes and merges them into 48 tools; then the LLM picks github_list_issues, the client sends tools/call, the server calls GitHub, and the result comes back](../../docs/assets/images/capstone/capstone-mcp-animated.gif)

*Loops every ~50 s. The tool counts are real (we started both servers and listed their tools).
The "3 issues" answer is only an example.*

| Step | What happens | Where in the code |
|---|---|---|
| 1 | Read the list of servers | `mcp_servers.json` |
| 2 | Fill `${GITHUB_TOKEN}` from `.env`, `${CWD}` with the current folder | `mcp/mcp_config.py` |
| 3 | Start each server (`npx -y @modelcontextprotocol/server-…`) | `client.session(name)` in `mcp/mcp_client.py` |
| 4 | Handshake: `initialize` | inside `client.session(name)` |
| 5–6 | `tools/list` → 26 + 14 tools come back | `load_mcp_tools(session, …)` |
| 7 | Prefix the names, merge with our 8 → **48 tools** | `tool_name_prefix=True`; `tools = [..., *mcp_tools]` in `agent/factory.py` |
| 8 | The LLM picks `github_list_issues(...)` | step 3 of the [8-step tool call](../../docs/concepts/02-agentic-ai/02-building-blocks.md) |
| 9 | The client sends `tools/call` through the pipe | the adapter does it for you |
| 10 | The server calls the GitHub API with your token | inside the GitHub server (not our code) |
| 11–12 | The result comes back; the LLM writes the answer | steps 5–7 of the tool call |

### 3. The files, one by one

![The MCP files in order: mcp_servers.json (what to start), mcp_config.py (fill the placeholders), mcp_client.py (start and ask), agent/factory.py (merge), main.py (once, at start-up)](../../docs/assets/images/capstone/capstone-mcp-files.svg)

**① `my_claude/mcp_servers.json`: the shopping list.** Each entry says *how to start* one server
(the `//` comments are added here to explain; the real file has none, JSON doesn't allow them):

```jsonc
"github": {
  "command": "npx",                                        // the program to run
  "args": ["-y", "@modelcontextprotocol/server-github"],   // -y = download it without asking
  "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}" },  // a placeholder, not the secret
  "transport": "stdio"                                     // talk through a pipe
}
```

**② `mcp/mcp_config.py`: fill in the blanks.** This file is committed to git, so it must not
contain the real token. `load_mcp_configs()` replaces every `${NAME}`:

| Placeholder | Becomes | Example (what we got when we ran it) |
|---|---|---|
| `${GITHUB_TOKEN}` | the value in `capstone_project/.env` | `ghp_…` (empty → a warning, see issue 27) |
| `${CWD}` | the folder you started my_claude in | `/home/user/Agentic-System-Design/sample_data/sample_project` |

`${CWD}` is special-cased because the shell doesn't set a `CWD` variable. Without that line the
filesystem server would get `""` as its folder.

**③ `mcp/mcp_client.py`: start the servers, keep them running, collect their tools.**

```python
client = MultiServerMCPClient(configs)
for name in configs:
    try:
        session = await stack.enter_async_context(client.session(name))  # start + initialize, stays open
        server_tools = await load_mcp_tools(session, server_name=name, tool_name_prefix=True)  # tools/list
    except Exception as e:
        logger.warning(f"MCP server '{name}' could not start, skipping its tools: {e}")
        continue
    tools.extend(server_tools)
```

Three things happen here:

- `client.session(name)` starts **one** server and says hello. Putting it on the `stack` (an
  `AsyncExitStack` that `main.py` keeps open) means the session **stays open** until my_claude
  exits. Why that matters: [section 4](#4-why-the-servers-keep-running).
- `load_mcp_tools(...)` asks `tools/list` and turns every MCP tool into a normal **LangChain
  tool**, with the server's name, description and arguments. That's why the agent can use them
  like ours. Each tool remembers its session, so every call goes to the running server.
- The `try` / `except`: if one server can't start (no Node.js, no internet, a typo in the JSON),
  you get a WARNING and my_claude starts **without that server's tools**, instead of not starting
  at all. We tested it with a fake server: `MCP server 'broken' could not start, skipping its
  tools`, and the filesystem server's 14 tools still worked.

**④ `agent/factory.py`: merge.** `tools = [search_codebase, …our 7 others…, *mcp_tools]`. The `*`
spreads the 40 MCP tools into the same list: 48 in total.

**⑤ `main.py`: do it once, close it at the end.** The agent (and so the servers) is built
**once** in `initialize()`, not on every `/ask`. Starting servers is slow (the very first time,
`npx` even downloads them). `main.py` opens the stack together with the memory database:

```python
async with (
    AsyncSqliteSaver.from_conn_string(get_checkpointer_db_path()) as checkpointer,
    AsyncExitStack() as mcp_stack,                     # holds one session per MCP server
):
    llm, embedder, index, agent, session_id = await initialize(checkpointer, mcp_stack)
    ...                                                # the chat loop
# leaving the block (/exit, Ctrl+C, Ctrl+D) closes the database AND stops the servers
```

### 4. Why the servers keep running

![Before: client.get_tools() made a new session for every tool call, so 3 calls meant 4 server starts. Now: one session per server, started once and used for every call, stopped on /exit](../../docs/assets/images/capstone/capstone-mcp-sessions.svg)

The first version used the short way, `tools = await client.get_tools()`. It's simple, but the
library's own docstring warns: *"A new session will be created for each tool call"*. For a stdio
server a new session means a **new server program**: start it, say hello, run one tool, stop it.
Every single tool call.

You can see it in the log. While answering one question, this line appeared **again**:

```text
GitHub MCP Server running on stdio
```

The server prints it every time it starts (on stderr, see
[stdio](../../docs/concepts/02-agentic-ai/06-mcp-transports.md#1-stdio-the-server-is-a-program-on-your-computer)).
Now `client.session(name)` opens one session per server at start-up and keeps it. In our test
with the filesystem server, 3 tool calls in a row printed that line **once**, and the calls took
0.00–0.02 s each.

| | `client.get_tools()` (before) | `client.session()` + `AsyncExitStack` (now) |
|---|---|---|
| Server starts for 3 tool calls | 4 (1 to list the tools + 1 per call) | **1** |
| Time per tool call | Includes starting a program | Only the call itself |
| A server that keeps state (open files, a login) | Forgets it after every call | Keeps it for the whole run |
| Code | 1 line | ~10 lines |
| Who stops the servers | Each call stops its own | The stack, when my_claude exits |

> 🛑 **Ctrl+C is clean now too.** Before, Ctrl+C printed a long `KeyboardInterrupt` traceback.
> Now Ctrl+C (or Ctrl+D) at the `>` prompt prints `Goodbye!`, and Ctrl+C while an answer is
> running prints `Stopped. Goodbye!`. Either way the `async with` block closes the database and
> stops both servers.

### 5. Why did everything become `async`?

Look at the code: `async def build_agent`, `await get_mcp_tools()`, `await agent.ainvoke(...)`,
`AsyncSqliteSaver`, `asyncio.run(...)`. Why?

Talking to a server through a pipe means a lot of **waiting**: send a request, wait for the
answer. `async` lets Python wait **without freezing**. And the MCP library (`langchain-mcp-adapters`)
only offers async functions, so everything that calls it had to become async too.

> 🍽️ **Analogy:** a waiter who takes your order, then serves other tables while the kitchen
> cooks (async), instead of standing still at the kitchen door until your food is ready (sync).

| Before (sync) | After (async) | Why it changed |
|---|---|---|
| `def build_agent()` | `async def build_agent(checkpointer, mcp_stack)` | It must `await get_mcp_tools()` |
| `agent.invoke(...)` | `await agent.ainvoke(...)` | MCP tools can only be called async |
| `SqliteSaver` | `AsyncSqliteSaver` | An async agent needs an async checkpointer |
| `run()` loops directly | `asyncio.run(_run_async())` | Starts the async world once, at the top |

### 6. What tools did we get?

We started both servers and listed their tools (`get_mcp_tools()`). The names are real:

| Server | Only reads | Changes something |
|---|---|---|
| **GitHub** (26) | `github_list_issues`, `github_get_issue`, `github_search_code`, `github_get_file_contents`, `github_list_commits`, `github_list_pull_requests`, `github_get_pull_request`, … (14) | `github_create_issue`, `github_add_issue_comment`, `github_create_branch`, `github_push_files`, `github_create_pull_request`, `github_merge_pull_request`, `github_create_repository`, … (12) |
| **Filesystem** (14) | `filesystem_read_text_file`, `filesystem_list_directory`, `filesystem_directory_tree`, `filesystem_search_files`, `filesystem_get_file_info`, … (10) | `filesystem_write_file`, `filesystem_edit_file`, `filesystem_create_directory`, `filesystem_move_file` (4) |

Examples of what you can now ask, and the tool the LLM would most likely pick:

| You ask | Tool |
|---|---|
| "List the open issues in prudhivi99/Agentic-System-Design" | `github_list_issues` |
| "What changed in the last 5 commits?" | `github_list_commits` |
| "Show me the folder tree of this project" | `filesystem_directory_tree` |
| "Change `max_tasks` to 20 in billing.py" | `filesystem_edit_file` (edits **part** of a file, which our `write_file` can't) |
| "Open an issue: login page is slow" | `github_create_issue` ⚠️ changes GitHub |

We tried `filesystem_list_directory(path=".")` from `sample_project`: it returned
`[FILE] audit_log.py, [FILE] auth.py, … [DIR] integrations`. And asking it for `/etc/hostname`
returned **"Access denied - path outside allowed directories"**: the filesystem server only works
inside the folder it was given (`${CWD}`). Our own file tools don't have that protection yet
([issue 24](roadmap.md#known-issues)).

### 7. Why `tool_name_prefix=True`?

![Without the prefix our read_file and the server's read_file have the same name and one replaces the other; with it they become read_file and filesystem_read_file; but two sets of file tools remain](../../docs/assets/images/capstone/capstone-mcp-prefix.svg)

The filesystem server has tools called `read_file`, `write_file`, `list_directory`… exactly like
ours. Two tools with one name: the LLM can't tell them apart, and one silently replaces the
other. The prefix makes every name `<server>_<tool>`, so all 48 are unique.

The catch that remains: **two sets of file tools** that do the same job with different argument
names (`directory` vs. `path`). In an earlier test the model called `filesystem_list_directory` with our
argument name `directory`, got "Input validation error", and gave up. Keeping one set is the
fix ([issue 26](roadmap.md#known-issues)).

### 8. The price of 40 extra tools

Every tool's name, description and arguments are sent to the LLM on **every** LLM call (step 2
of the tool call). We measured the size of those descriptions:

| Tools | Characters | About tokens (÷ 4) |
|---|---|---|
| Our 8 | 2,141 | ~540 |
| GitHub's 26 | 18,010 | ~4,500 |
| Filesystem's 14 | 8,971 | ~2,240 |
| **All 48** | **29,122** | **~7,300 per LLM call** |

So the tool list alone is bigger than the whole chat history we keep after summarizing
(~3,000, see [memory](memory.md)). More tools also means more choices to get wrong. Load only the
servers (or tools) the agent really needs ([issue 32](roadmap.md#known-issues)).

### Our tools vs. MCP tools

| | Our tools (`tools/`) | MCP tools |
|---|---|---|
| Who wrote them | Us | Other people (here: the MCP team) |
| Where they run | Inside my_claude (Python) | In a separate program (Node.js) |
| How my_claude calls them | A normal function call | `tools/call` through a pipe |
| Start-up cost | None | Starting the servers (first time: an `npx` download) |
| To the LLM | A tool | A tool, exactly the same |

## Setup

1. **Node.js** must be installed (the servers run with `npx`). Check: `node --version`.
2. Put a GitHub token in `capstone_project/.env`: `GITHUB_TOKEN=...` (fine-grained, only the
   repos you need, read-only if you only want to read).
3. Start my_claude as usual. The **first** start downloads both servers and can take a minute.

## Don't forget these lines

| Line | Where | If you forget it |
|---|---|---|
| `"${GITHUB_TOKEN}"`, never the real token | `mcp_servers.json` | Your token gets committed to GitHub |
| `GITHUB_TOKEN=...` | `.env` | The server starts, but every `github_…` call fails (auth) |
| `tool_name_prefix=True` | `mcp/mcp_client.py` | Name clash: the server's `read_file` replaces ours |
| `*mcp_tools` in `tools=[...]` | `agent/factory.py` | The servers run, but the LLM never sees their tools |
| `await` / `ainvoke` | `factory.py`, `orchestrator.py` | "coroutine was never awaited", or MCP tools fail |
| Build the agent once | `main.py` → `initialize()` | Servers restarted on every question: very slow |
| `AsyncExitStack() as mcp_stack` | `main.py` | The sessions close right after start-up, or the servers never stop |
| `client.session(name)`, not `get_tools()` | `mcp/mcp_client.py` | A new server program on every tool call |

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "MCP tools are different for the LLM" | After `load_mcp_tools()` they're normal LangChain tools | Treat them like any tool |
| "my_claude talks to GitHub" | The **GitHub server** talks to GitHub; my_claude only talks to the server | Draw it: my_claude → pipe → server → github.com |
| Connecting every server you find | Each adds tool descriptions to every call (cost) and more ways to choose wrong | Only the servers this agent needs |
| A token with full access | A wrong tool call can merge or push to any repo | Fine-grained token, fewest repos, read-only when possible |
| Thinking "it hangs" on the first start | `npx` is downloading the servers | Wait once; later starts are fast |
| Using `client.get_tools()` in a long-running app | It starts a new server for every tool call | Open one `client.session()` per server and keep it |

## Check yourself

1. Why use the GitHub MCP server instead of writing GitHub tools ourselves?
2. What are the 5 MCP files/places, and what does each do?
3. Why does `mcp_servers.json` say `${GITHUB_TOKEN}` instead of the real token?
4. Why `tool_name_prefix=True`? What problem is still left after it?
5. Why did `build_agent` and `handle_query` become `async`?
6. The LLM calls `github_list_issues`. Who actually talks to github.com?
7. Why does my_claude use `client.session()` + `AsyncExitStack` instead of `client.get_tools()`?
8. The GitHub server can't start (no internet). What happens now?

<details><summary>Answers</summary>

1. The server already has 26 tested GitHub tools. We'd have to learn the API and write all of
   them; with MCP it's one entry in a JSON file.
2. `mcp_servers.json` (which servers to start), `mcp_config.py` (fill the `${…}` placeholders),
   `mcp_client.py` (start them, `tools/list`, wrap as LangChain tools), `agent/factory.py` (merge
   into the 48 tools), `main.py` (build it all once at start-up).
3. The JSON is committed to git. The real token stays in `.env` (never committed);
   `mcp_config.py` fills it in at run time.
4. The filesystem server's tools have the same names as ours, so one would replace the other.
   Left over: two sets of file tools doing the same job, with different argument names.
5. MCP talks to servers through pipes, and the MCP library is async-only. So everything that
   calls it (building the agent, running it, the checkpointer) became async.
6. The GitHub MCP server, using your token. my_claude only sends `tools/call` through the pipe.
7. `get_tools()` makes a new session, so a new server program, for every tool call. One session
   per server, kept open by the stack, starts each server once; the stack stops them on exit.
8. A WARNING says the server was skipped; my_claude starts with our 8 tools and the filesystem
   server's 14, without the `github_` tools.

</details>

---

[← Tools](tools.md) · [Architecture](architecture.md) · [Roadmap](roadmap.md)
