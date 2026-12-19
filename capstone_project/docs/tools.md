# Tools: why my_claude needs them, and which ones it has

> ⏱ 15 min · Prerequisites: [the 8-step tool call](../../docs/concepts/02-agentic-ai/02-building-blocks.md) ·
> [Memory](memory.md) · Files: `agent/tools.py`, `tools/filesystem_tools.py`, `tools/terminal_tools.py`, `agent/factory.py`

## In one sentence

**An LLM can only write text. Tools are small Python functions that my_claude runs for it, so it
can look at your files, change them and run commands instead of guessing.**

## Why do we need them?

Think about what an LLM really is: a program that reads text and writes text. That's all. It
has **no eyes** (it can't open `task_service.py`), **no hands** (it can't save a file) and **no
terminal** (it can't run `pytest`). What it "knows" about code comes from training, long before
your project existed.

So when you ask it about **your** code, without tools it can only do two things: **guess**, or
**tell you to do it yourself**.

![Without tools the LLM guesses the line count, invents a tests folder and hands you code to paste; with tools it runs wc -l, checks the folder and edits the file itself](../../docs/assets/images/capstone/capstone-tools-why.svg)

These are real questions about `sample_project`. We ran the tools to get the "with tools"
answers: `wc -l task_service.py` really says **138**, and `file_exists(".../tests")` really
says **False**. The "without tools" answers are examples of the kind of guess an LLM makes:
they **sound** right, which is exactly the danger.

| | Without tools | With tools |
|---|---|---|
| "How many lines…?" | A guess | Counted (`wc -l`) |
| "Is there a tests folder?" | Made up, sounds likely | Checked (`file_exists`) |
| "Add a docstring" | Code for **you** to paste | The file is changed |
| "Do the tests pass?" | "They should" | Run them, read the output |
| Can it be wrong? | Often, and confidently | Only if it reads the result wrong |

> 💡 Phase 2 already had one tool, `search_codebase`. That's why `/ask` could answer about your
> code at all. The new tools add **exact files** and **commands** on top of search.

## How it works

### 1. What the LLM actually sees of a tool

The LLM never sees your Python code. `@tool` turns the function's **name**, **docstring** and
**argument types** into a small description, and that is sent to the LLM in step 2 of the
[tool call](../../docs/concepts/02-agentic-ai/02-building-blocks.md). This is the real one for
`read_file` (printed with `convert_to_openai_tool`):

```json
{ "type": "function",
  "function": {
    "name": "read_file",
    "description": "Read and return the contents of a file.",
    "parameters": { "type": "object",
                    "properties": { "file_path": { "type": "string" } },
                    "required": ["file_path"] } } }
```

So the docstring is not a comment for humans: it's **the instructions the LLM reads** to decide
when to use the tool. And the LLM only **asks** (`read_file(file_path="task_service.py")`).
my_claude runs the function and sends the result back.

### 2. The toolbox: 9 tools in 3 groups

![9 tools in 3 groups: find (search_codebase), files (list, exists, read, write, append, delete) and terminal (run_command, run_in_directory), coloured by risk](../../docs/assets/images/capstone/capstone-toolbox.svg)

| Group | Tools | Good for | File |
|---|---|---|---|
| 🔎 **Find** | `search_codebase` | "Where is the code about X?" (by meaning, from the index) | `agent/tools.py` |
| 📁 **Files** | `list_directory`, `file_exists`, `read_file` | Look: what's in a folder, the exact file as it is **now** | `tools/filesystem_tools.py` |
| 📁 **Files** | `write_file`, `append_file`, `delete_file` | Change: create, edit, remove files | `tools/filesystem_tools.py` |
| 💻 **Terminal** | `run_command`, `run_in_directory` | Check: run tests, `git status`, compile, count | `tools/terminal_tools.py` |

All 9 are listed in `build_agent()` (`agent/factory.py`): `tools=[search_codebase, run_command, …]`.
A tool that isn't in that list doesn't exist for the LLM.

#### Why both `search_codebase` **and** `read_file`?

| | `search_codebase` | `read_file` |
|---|---|---|
| Finds by | Meaning ("task limit" finds `PlanTier.max_tasks`) | Exact path |
| You need to know the file? | No | Yes |
| Returns | 5 chunks from **different** files | One **whole** file |
| Up to date? | As of the last indexing (start-up) | Always: it reads the disk now |
| Typical use | Step 1: find **where** | Step 2: see **exactly what** is there |

### 3. One request, several tool calls

A real task needs **several** tools in a row. The agent loops: think → call a tool → read the
result → think again, until it's done:

![Add a docstring: 1 search_codebase finds the lines, 2 read_file reads the whole file, 3 write_file writes it back, 4 run_in_directory checks it compiles](../../docs/assets/images/capstone/capstone-tools-trace.svg)

1. **Find where**: `search_codebase` → `task_service.py`, `create_task` at lines 36–63.
2. **See what**: `read_file` → the whole file, 138 lines.
3. **Change it**: `write_file` with **all** the lines plus the docstring.
4. **Check it**: `python -m py_compile task_service.py` → no output means no syntax error.

> ⚠️ **Why step 2 matters:** `write_file` **replaces the whole file**. If the LLM writes only the
> changed function, the rest of the file is gone. An "edit part of a file" tool is on the
> [roadmap](roadmap.md) (phase 5).

### 4. With tools comes risk

Tools make the agent **useful**, and also **dangerous**. Read tools can only show something;
write tools can lose work; terminal tools can do anything you can do in a terminal.

| Risk level | Tools | Worst case | Today in my_claude |
|---|---|---|---|
| 🟢 Read | `search_codebase`, `read_file`, `list_directory`, `file_exists` | Reads a secret (e.g. `~/.ssh`, another project's `.env`) | Any path is allowed ([issue 24](roadmap.md#known-issues)) |
| 🟠 Write | `write_file`, `append_file` | Overwrites real work | Runs without asking ([issue 22](roadmap.md#known-issues)) |
| 🔴 Delete / run | `delete_file`, `run_command`, `run_in_directory` | Deletes files, runs `rm`, `git reset --hard`… | A small blocklist, easy to get around ([issue 23](roadmap.md#known-issues)) |

The fix is a **guardrail**: the agent must **ask you** before any 🟠 or 🔴 tool runs (LangChain's
`HumanInTheLoopMiddleware`), and file tools should only accept paths inside the project. Both
are in phase 5 of the roadmap.

What the tools already do well:

- They **return an error as text** instead of crashing (`"Error: file not found: …"`). The LLM
  reads that like any result, and can fix its mistake (e.g. try another path).
- Commands stop after **30 seconds**, so a hanging command can't freeze my_claude.
- Files over **10 MB** aren't read, so one huge file can't flood the context.

## Don't forget these lines

| Line | Where | If you forget it |
|---|---|---|
| `@tool` above the function | each tool file | It's a normal function: it can't be given to the agent |
| A clear **docstring** | each tool | The LLM doesn't know when to use it (or uses it at the wrong time) |
| **Type hints** (`file_path: str`) | each tool | The LLM doesn't know which arguments to send |
| Add it to `tools=[...]` | `agent/factory.py` | The LLM never sees the tool |
| `return "Error: …"` instead of raising | each tool | The LLM can't read what went wrong and try again |
| `timeout=` on `subprocess.run` | `terminal_tools.py` | One stuck command freezes the whole app |
| Tell the LLM when to use the tools | `SYSTEM_PROMPT` | Today it only mentions `search_codebase` ([issue 25](roadmap.md#known-issues)) |

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "The LLM runs the tool" | The LLM only **asks**; your app runs it | Remember the 8 steps: ask (3), run (4) |
| A vague docstring ("does file stuff") | The docstring **is** the tool's instructions | Say what it does, what it returns, when to use it |
| Giving the agent every tool "just in case" | More tools = more confusing choices, more tokens per call, more risk | Only the tools this agent needs |
| Writing a file without reading it first | `write_file` replaces everything | Read → change → write the whole content |
| Trusting a blocklist for safety | There are endless ways to write a dangerous command | Ask a human, or allow only safe commands |
| Raising exceptions in tools | The run stops, or the LLM gets no useful message | Return a clear error string |

## Check yourself

1. Why can't an LLM answer "how many lines is `task_service.py`?" correctly without tools?
2. What three parts of a Python function become the tool description the LLM sees?
3. When would the agent use `search_codebase`, and when `read_file`?
4. Why must the agent read a file before `write_file`?
5. Which of the 9 tools would you make the agent **ask** before using, and why?
6. A tool can't find a file. Why is `return "Error: file not found"` better than raising an exception?

<details><summary>Answers</summary>

1. It has never seen the file; it can only guess. With `run_in_directory("wc -l task_service.py")` it counts: 138.
2. The name, the docstring (description) and the argument type hints (parameters).
3. `search_codebase` when it doesn't know where something is (search by meaning). `read_file` when it knows the file and needs the exact, current content.
4. `write_file` replaces the whole file. Without the full current content, it would delete everything it didn't rewrite.
5. `write_file`, `append_file`, `delete_file`, `run_command`, `run_in_directory`: they change or delete things, or can run anything. Read-only tools are safe enough to run without asking.
6. The error goes back to the LLM as a normal result, so it can understand the mistake and try again (another path). An exception would stop the run or give it nothing useful.

</details>

---

[← Memory](memory.md) · [Architecture](architecture.md) · [Roadmap](roadmap.md) · [Next: MCP →](mcp.md)
