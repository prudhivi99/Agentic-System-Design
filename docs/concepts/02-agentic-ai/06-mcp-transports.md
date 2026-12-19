# 6. MCP transports: stdio or HTTP? Local or remote?

> ⏱ 20 min · Prerequisites: [MCP](05-mcp.md) (host, client, server, `tools/list`, `tools/call`) · [← MCP](05-mcp.md) · [Learning path](README.md)

## In one sentence

**A local MCP server is a program on your own computer that the host starts and talks to through
pipes (stdio); a remote MCP server is already running on another computer, and you reach it at
a URL (Streamable HTTP). Pick by asking: where must the tool run, and who else needs it?**

## Why do we need it?

On the [MCP page](05-mcp.md) we saw that the messages are always the same (`tools/list`,
`tools/call`). But they still have to **travel** from the host to the server somehow, and the
server has to **run** somewhere. Pick the wrong place and things break:

| You want… | Wrong choice | What goes wrong |
|---|---|---|
| The agent to read **your project files** | A server in the cloud | It can't see your laptop. Your files aren't there |
| The whole team to use the **company database** | A local server on every laptop | Every laptop needs the database password; 20 copies to update |
| **Slack** in your agent | Write and run your own Slack server | Slack already hosts one; you'd maintain code for nothing |

So there are two questions, and beginners often mix them up:

| Question | Word for it | Answers |
|---|---|---|
| **Where** does the server program run? | location | **local** (your computer) or **remote** (another computer) |
| **How** do the messages travel? | transport | **stdio** (pipes) or **Streamable HTTP** (a URL) |

Usually they go together: **local = stdio**, **remote = Streamable HTTP**. We'll see the
exceptions at the end.

## How it works

### 1. stdio: the server is a program on your computer

Every program has three standard "pipes": **stdin** (what goes in), **stdout** (what comes out)
and **stderr** (error and log messages). *stdio* = standard input/output. With this transport the
host **starts the server as a child program** and uses those pipes as the wire:

![stdio transport: on your laptop the host starts the MCP server as a child program, sends JSON requests on its stdin, reads answers on its stdout, and the server's logs go to stderr](../../assets/images/02-agentic-ai/mcp-stdio.svg)

1. **The host starts the program.** In my_claude that's `npx -y @modelcontextprotocol/server-filesystem <folder>`.
2. **Requests go in on stdin**, one line of JSON per message.
3. **Answers come out on stdout**, also one line of JSON.
4. **Logs go to stderr.** They aren't MCP messages, so they show up in your terminal. That's the
   `GitHub MCP Server running on stdio` line you saw in my_claude's output.

When the host stops, the pipes close and the server stops too.

**Try it yourself: talk to a server with no agent at all.** Because stdio is just text lines,
you can type them by hand. We sent three lines into the filesystem server (a hello, "I'm ready",
then a tool call) and read what came out:

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"by-hand","version":"0"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_directory","arguments":{"path":"'$PWD'/sample_data/sample_project"}}}' \
  | npx -y @modelcontextprotocol/server-filesystem $PWD/sample_data/sample_project
```

What came back on stdout (shortened):

```text
{"result":{"protocolVersion":"2025-06-18", … "serverInfo":{"name":"secure-filesystem-server"}},"jsonrpc":"2.0","id":1}
{"result":{"content":[{"type":"text","text":"[FILE] audit_log.py\n[FILE] auth.py\n[FILE] billing.py\n … [DIR] integrations …"}]},"jsonrpc":"2.0","id":2}
```

And on stderr: `Secure MCP Filesystem Server running on stdio`. That's all stdio is: **the host
writes lines into a program and reads lines back.** `MultiServerMCPClient` does exactly this for
my_claude.

### 2. Streamable HTTP: the server lives at a URL

Here nobody starts a program for you. The server is **already running** on another computer
(GitHub's, Slack's, your company's) and waits for requests at a **URL**, like a website does:

![Streamable HTTP transport: the server runs on another computer at a URL; several hosts send POST requests with a token, each gets its own session id, and answers come back as JSON or a stream](../../assets/images/02-agentic-ai/mcp-http.svg)

1. **The client sends an HTTP `POST`** to one address (for example `https://api.githubcopilot.com/mcp/`),
   with the same JSON message as before, plus a **login** (a token, or an OAuth sign-in).
2. **The answer comes back** either as one JSON reply, or as a **stream** of events. The stream is
   the "streamable" part: a long job can send progress updates before the final result.

Because it's a URL, **many hosts can use the same server at once.** The server tells them apart
with a **session id**, which it sends back after the hello and the client repeats on every request.

**Try it yourself.** We ran a test server (`@modelcontextprotocol/server-everything`) in HTTP
mode on our own machine, then connected two clients with `curl`:

| What we sent | What came back |
|---|---|
| Client A: `initialize` | `mcp-session-id: e6259815-…` |
| Client A: `tools/call echo "hello from A"` | `Echo: hello from A` |
| Client B: `initialize` | `mcp-session-id: a4c87a3a-…` (a different one) |
| Client B: `tools/call echo "hello from B"` | `Echo: hello from B` |
| A request with **no** session id | `HTTP 400` (refused) |

One server, two clients, each in its own session. That's impossible with stdio, where each host
starts its own private copy.

> 🕰️ **Older name: "SSE".** Before 2025, MCP's HTTP transport was called *HTTP+SSE* and used two
> addresses. Streamable HTTP replaced it. You'll still see `"transport": "sse"` in old examples;
> for new servers use `streamable_http`.

### 3. stdio vs. Streamable HTTP side by side

| | **stdio** | **Streamable HTTP** |
|---|---|---|
| Who starts the server | **The host**, as a child program | **Nobody**: it's always running |
| Where it runs | Your computer | Usually another computer (can be yours, see section 6) |
| How you point to it | A **command**: `npx -y …` | A **URL**: `https://…/mcp` |
| Who can use it | Only the host that started it | Many hosts and people at once |
| Login | None: it runs as you, with your files | A token or OAuth, because anyone on the network could call it |
| Needs installing | Yes (Node.js, Python, Docker… whatever the server is written in) | No, just the URL |
| Updates | You update your copy | The provider updates it for everyone |
| Speed | Very fast (a pipe on the same machine) | A network trip per call |
| Lives as long as | The host | The provider keeps it running |

### 4. Local or remote? Ask where the **server** runs

This is the part that confuses everyone: **"local" is about where the server program runs, not
about where its work happens.** Our own my_claude shows all three cases:

![Three setups: A, local server, local work (filesystem server); B, local server, remote work (our GitHub server runs on the laptop and calls api.github.com); C, remote server (GitHub's hosted MCP server over Streamable HTTP)](../../assets/images/02-agentic-ai/mcp-three-setups.svg)

- **A. Local server, local work: the filesystem server.** It runs on your laptop and reads your
  project files. Nothing leaves the laptop, so no token is needed.
- **B. Local server, remote work: our GitHub server.** The *server* runs on your laptop (`npx`
  started it, it talks stdio), but its *tools* call `api.github.com` over the internet with your
  `GITHUB_TOKEN`. It's still a **local** server: you installed it, you run it, it stops when
  my_claude stops.
- **C. Remote server: GitHub's hosted MCP server.** GitHub runs the server on its own computers
  at `https://api.githubcopilot.com/mcp/`. You install nothing; you send your token in an HTTP
  header. my_claude doesn't use this yet ([roadmap issue 28](../../../capstone_project/docs/roadmap.md#known-issues)
  suggests it, because the npm server in B is archived).

B and C give the agent the **same kind of GitHub tools**. The difference is who runs and updates
the server program: you (B) or GitHub (C).

### 5. When to use which

![Decision: 1. Does the tool need things only on your computer? Yes: local server with stdio. No: 2. Do many people or apps need the same server, or does the provider keep the code and secrets? Yes: remote server with Streamable HTTP. No: either works; start local](../../assets/images/02-agentic-ai/mcp-local-or-remote.svg)

Real examples, with the reason:

| Tool the agent needs | Pick | Why |
|---|---|---|
| Read and edit the project files | 🖥️ **local** · stdio | The files are only on your laptop |
| Run tests, `git`, shell commands | 🖥️ **local** · stdio | They must run on your machine, in your project |
| A SQLite file, a local Postgres in Docker | 🖥️ **local** · stdio | The data is on your machine |
| Control your browser or IDE | 🖥️ **local** · stdio | The app is open on your screen |
| GitHub, Slack, Jira, Notion | ☁️ **remote** · HTTP (if the company offers one) | They host it, update it and handle login; nothing to install |
| The company's customer database | ☁️ **remote** · HTTP | One server for the whole team; the DB password stays on the server, not on 20 laptops |
| Web search, weather, maps | ☁️ **remote** · HTTP | Shared, public data; nothing local to read |
| Something only you use, no local files | Either | Start local (simplest); move it to remote when others need it |

And the other way round, when **not** to use each:

| Don't use… | When… | Because |
|---|---|---|
| **stdio / local** | Many people need the same tool | Everyone installs, configures and updates their own copy, and holds the secrets |
| **stdio / local** | The host can't run programs (a web app, a phone app) | There's no computer of yours to start the server on |
| **HTTP / remote** | The tool needs your files or your terminal | The remote server can't reach your laptop |
| **HTTP / remote** | You don't trust the provider with your data | Every request (arguments and results) goes to their computers |

### 6. The exceptions (so they don't surprise you)

| Setup | Example | When it makes sense |
|---|---|---|
| **Local server, HTTP transport** | Our test above: `server-everything` on `http://localhost:3001/mcp` | Several apps on your laptop (my_claude, Claude Desktop, your IDE) share **one** running server |
| **Same server, both ways** | GitHub's server: run it yourself (Docker, stdio) **or** use the hosted one (HTTP) | Many servers offer both; pick by the questions above |
| **A remote server behind a local one** | Setup B above | Common: a small local program that calls a web API for you |

### 7. In our capstone: what changes in `mcp_servers.json`

Today both servers are local, so each entry has a **command**:

```json
"filesystem": {
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "${CWD}"],
  "transport": "stdio"
}
```

A remote server has a **URL** instead of a command (example only, not in our config):

```json
"github": {
  "transport": "streamable_http",
  "url": "https://api.githubcopilot.com/mcp/",
  "headers": { "Authorization": "Bearer ${GITHUB_TOKEN}" }
}
```

Nothing else in my_claude changes: `mcp_config.py` fills `${GITHUB_TOKEN}` from `.env` (it does
this everywhere in the file, headers too), and `mcp_client.py` opens a session the same way. We
checked: pointing our `get_mcp_tools()` code at the local HTTP test server gave 13 tools, and
`everything_echo("hi over HTTP")` answered `Echo: hi over HTTP`. See the
[capstone MCP page](../../../capstone_project/docs/mcp.md) for the full code.

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "Local means it never uses the internet" | Local is about where the **server** runs. Our GitHub server is local but calls github.com | Ask "where does the server program run?" |
| "Remote servers can read my files" | A remote server runs on someone else's computer. It only sees what you send it | Use a local server for files |
| Printing debug text with `print()` in a stdio server | stdout **is** the wire: a stray line breaks the JSON messages | Log to stderr (that's why servers print "running on stdio" there) |
| Putting the token straight into `mcp_servers.json` | The file is in git: the secret leaks | A `${GITHUB_TOKEN}` placeholder, the real value in `.env` |
| A remote server with no login | Anyone who finds the URL can call your tools | Always require a token or OAuth on HTTP servers |
| Expecting two hosts to share one stdio server | Each host starts its own private copy | Use HTTP if they must share one |
| Using `"transport": "sse"` for a new server | That's the old HTTP transport, replaced in 2025 | `"streamable_http"` |

## Check yourself

1. What does *stdio* stand for, and what travels on stdin, stdout and stderr?
2. Who starts a stdio server? Who starts a Streamable HTTP server?
3. Our GitHub server calls `api.github.com`. Is it a local or a remote server? Why?
4. You want your whole team's agents to query the company database. Local or remote, and why?
5. You want the agent to run `pytest` in your project. Local or remote, and why?
6. Two clients connect to the same HTTP server. How does the server tell them apart?
7. Why must a stdio server never `print()` debug text to stdout?
8. What do you change in `mcp_servers.json` to move from a local GitHub server to GitHub's hosted one?

<details>
<summary>Answers</summary>

1. Standard input/output. Requests go **in** on stdin, answers come **out** on stdout (one JSON
   line each); stderr carries logs, which show up in your terminal.
2. stdio: the **host** starts it as a child program. HTTP: **nobody** in your setup; it's
   already running on its provider's computer.
3. **Local.** The server program runs on your laptop (started by `npx`, stops with my_claude).
   That its tools call a web API doesn't change where the server runs.
4. **Remote** (HTTP): one shared server, the database password stays on the server, one copy to
   update.
5. **Local** (stdio): the tests and the project files are on your machine.
6. With a **session id**: the server sends one after the hello (`mcp-session-id`), and the client
   sends it on every request. A request without one was refused with HTTP 400 in our test.
7. stdout is the wire to the host. Any extra text there isn't a valid MCP message and breaks the
   conversation.
8. Replace `command` / `args` / `"transport": "stdio"` with `"transport": "streamable_http"`, a
   `url`, and an `Authorization` header that uses `${GITHUB_TOKEN}`.

</details>

---

[← MCP](05-mcp.md) · [Back to learning path](README.md) · Next: [Context engineering →](../04-context-engineering/README.md)
