# 5. MCP: one standard way to plug tools into agents

> ⏱ 15 min · Prerequisites: [Building blocks](02-building-blocks.md) (the 8-step tool call) · [← Use cases](04-use-cases.md) · [Learning path](README.md) · [Transports →](06-mcp-transports.md)

## In one sentence

**MCP (Model Context Protocol) is a standard "plug shape" for tools: a tool is written once as
an MCP server, and any agent app with an MCP client can use it.**

## Why do we need it?

### Before AI: apps talked to APIs over HTTP

A normal app calls a service through its **API**: it sends an HTTP **request** and gets a
**response**. Every API has its own URLs, its own arguments and its own login. That was fine,
because a **programmer** read the API docs and wrote the code by hand, once per API.

### With agents: the LLM picks tools at run time

In an agent, the **LLM** decides which tool to call (step 3 of the
[8-step tool call](02-building-blocks.md), section 3). To do that, every tool needs a name, a
description and a list of arguments, in a format the app can send to the LLM. And the app must
know how to actually run it.

Agents want **many** tools:

| Kind of tool | Examples |
|---|---|
| Terminal tools | run a command, run the tests |
| File system tools (CRUD) | create, read, update, delete a file |
| Your accounts | calendar, email (Gmail), notifications |
| Online services | GitHub, Google Search, a broker like Zerodha |

Without a standard, **every app** writes **its own wrapper** for **every tool**. 3 apps and 4
tools = 12 wrappers, all slightly different. Add one tool, and every app has to write it again.
That is the problem MCP solves: it is the **rules (a protocol)** both sides agree on.

![Without a standard, 3 apps × 4 tools = 12 custom integrations; with MCP, 3 clients + 4 servers = 7 pieces, each written once](../../assets/images/02-agentic-ai/mcp-why.svg)

> 🔌 **Analogy: USB-C.** Before USB-C, every phone had its own charger. Now one plug shape
> works with any charger. MCP is the USB-C port for AI tools.

## How it works

### 1. Three roles: host, client, server

| Role | What it is | Example |
|---|---|---|
| **Host** | The app the user talks to. It contains the LLM. | `my_claude`, Claude Desktop, VS Code |
| **MCP client** | A small connector **inside** the host. One per server. | "client 3" talks to GitHub only |
| **MCP server** | A program that **exposes a set of tools** (its tool list). | GitHub server: `list_prs`, `create_issue` |

![MCP architecture: the host app holds the LLM and one client per server; local servers use stdio, remote servers use streamable HTTP; every server answers tools/list and tools/call](../../assets/images/02-agentic-ai/mcp-architecture.svg)

Read the picture in this order:

1. The **host** starts, and creates **one client per server** it wants to use.
2. Each client has a **one-to-one** connection to **one** server. Client 3 never talks to the Email server.
3. Each client asks its server **`tools/list`**: *"what tools do you have?"* The server answers
   with names, descriptions and arguments.
4. The host puts **all** these tools together and gives them to the LLM.
5. When the LLM wants a tool, the right client sends **`tools/call`**: *"run `create_issue`
   with these arguments"*. The **server** runs it and sends back the result.

The messages themselves are small JSON objects (the format is called **JSON-RPC**). For example,
step 5 looks roughly like this:

```json
{ "jsonrpc": "2.0", "id": 7, "method": "tools/call",
  "params": { "name": "create_issue", "arguments": { "title": "Login page is slow" } } }
```

> Servers can offer more than tools (also **resources**, like files to read, and **prompts**,
> ready-made templates). Tools are the part agents use most, so we focus on them.

### 2. Two transports: how the messages travel

A **transport** is the "wire" between a client and its server. The messages are the same; only
the wire changes.

| | **stdio** | **Streamable HTTP** |
|---|---|---|
| Where the server runs | On **your machine**, started by the host | On **another machine** (the internet, your company's servers) |
| How they talk | The host starts the server as a program and writes to its standard input; the server answers on standard output | Normal HTTP requests to a URL; the server can stream answers back |
| Login | Not needed: it's your own computer | Usually needed (a token or OAuth) |
| Good for | Files, terminal, local tools, anything private | Shared services: GitHub, search, a broker |

> 💡 **"MCP servers can run locally too."** Yes, and many do. A local file-system server is just a
> program on your laptop that the host starts with stdio. Nothing goes over the internet.

> 👉 **When to pick which?** Local or remote, stdio or HTTP, with diagrams, real examples and a
> decision chart: [MCP transports](06-mcp-transports.md).

### 3. Where MCP fits in the 8-step tool call

MCP does **not** change the agent loop. It only changes **where the tool list comes from** and
**who runs the tool**.

![Step 0 tools/list at start-up, step 2 sends those tools to the LLM, step 4 the client sends tools/call and the server runs it, step 5 the result comes back](../../assets/images/02-agentic-ai/mcp-in-tool-flow.svg)

### With MCP vs. without MCP

| | Without MCP (our own tools) | With MCP |
|---|---|---|
| Where tools live | Python functions inside the app (`search_codebase` in `agent/tools.py`) | Separate server programs |
| Add a new tool | Write code inside **this** app | Connect an existing server (often someone else wrote it) |
| Reuse in another app | Copy the code | Any MCP host can connect to it |
| Who runs the tool | The app itself | The MCP server |
| Good when | 1–3 tools, only for this app | Many tools, shared between apps or teams |

### When to use MCP, and when not

| ✅ Use MCP when… | ❌ Skip MCP when… |
|---|---|
| A ready-made server already exists (GitHub, Gmail, a database) | You have one small tool used by one app |
| Several apps or agents need the same tools | You're still learning the tool-call loop (start plain) |
| The tool must run somewhere else (company server, user's laptop) | Speed matters a lot and an extra hop hurts |

### MCP vs. skills (a quick note)

People often mention them together. They solve **different** problems:

| | **MCP server** | **Skill** |
|---|---|---|
| What it gives the agent | **Abilities**: tools that connect to outside systems | **Know-how**: instructions (and maybe scripts) for a kind of task |
| Example | Gmail server: `send_email`, `read_inbox` | "How we write release notes": steps + a template |
| Analogy | A new **tool** in the toolbox | A **manual** on how to do a job |

A good agent often uses both: a skill says *how* to send the weekly report, and the email MCP
server actually *sends* it.

## In our capstone

my_claude is now an MCP **host**: at start-up it starts a **GitHub** and a **filesystem** MCP
server (stdio, with `npx`), asks both `tools/list`, and adds their 40 tools to its own 8.
Animated walkthrough, the files one by one, and what it costs:
[my_claude: MCP](../../../capstone_project/docs/mcp.md).

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "MCP is an AI model" | It's a **protocol**: rules for messages. No AI inside it. | Think "USB-C port", not "brain". |
| "The MCP server calls the LLM" | The **host** talks to the LLM. The server only runs tools. | Draw it: LLM ↔ host ↔ client ↔ server. |
| One client for many servers | Each client talks to **exactly one** server. | One client per server, all inside the host. |
| "MCP servers are always on the internet" | Many run locally with **stdio**. | Pick the transport by where the tool must run. |
| Connecting every server you can find | Each tool's description goes to the LLM: too many tools = confused choices, more tokens. | Connect only the servers this agent needs. |
| Trusting any server | A server can read your files or act for you. | Use servers you trust; give remote servers the smallest access. |

## Check yourself

1. What problem does MCP solve? Give the "apps × tools" numbers.
2. Name the three roles in MCP. Which one contains the LLM?
3. Can one MCP client talk to two servers?
4. What do `tools/list` and `tools/call` do, and at which steps of the 8-step loop are they used?
5. You want an agent to read files on your laptop. Which transport, and why?
6. What's the difference between an MCP server and a skill?

<details><summary>Answers</summary>

1. Without a standard, every app writes its own wrapper for every tool (3 apps × 4 tools = 12).
   With MCP, each app has a client and each tool a server, each written once (3 + 4 = 7).
2. Host, client, server. The **host** (the app) contains the LLM.
3. No. One client ↔ one server. The host creates one client per server.
4. `tools/list` asks the server for its tools (at start-up, to build the list sent in **step 2**).
   `tools/call` asks the server to run one tool (**step 4**); its answer is **step 5**.
5. **stdio**: the server runs on the same laptop, started by the host; nothing goes over the internet.
6. An MCP server gives the agent **abilities** (tools that act on outside systems). A skill gives
   it **know-how** (instructions for a kind of task).

</details>

---

[← Use cases](04-use-cases.md) · [Back to learning path](README.md) · [Next: stdio or HTTP? Local or remote? →](06-mcp-transports.md)
