# Short-term memory: how my_claude remembers the conversation

> ⏱ 15 min · Prerequisites: [Code walkthrough](code-walkthrough.md) (how `/ask` runs) and the
> theory page [Short-term memory](../../docs/concepts/04-context-engineering/02-short-term-memory.md) ·
> Files: `memory/short_term.py`, `memory/session.py`, `agent/factory.py`, `agent/orchestrator.py`, `main.py`

## In one sentence

**The LLM remembers nothing between calls, so a *checkpointer* saves every message of a
conversation in `.memory/memory.db`, under a `thread_id`, and loads them again on the next
`/ask`.**

## Why do we need it?

Try this in my_claude:

```
> /ask What does AuthService do?
  AuthService logs users in and checks their tokens…
> /ask What are the functions inside it?
```

Before memory, the second answer was useless: *"Inside what?"*. Why? Look at what the LLM
actually **received** on the second `/ask`:

![Before: only the second question is sent, so the LLM doesn't know what "it" is. Now: the checkpointer adds the earlier question and answer, so the LLM knows "it" = AuthService](../../docs/assets/images/capstone/capstone-memory-followup.svg)

An LLM is **stateless**: every call starts from zero. It only knows what is in the messages you
send **in that call**. The old `handle_query` sent one message (the new question), so "it" had
nothing to point to.

So "memory" is not something inside the LLM. **Memory = your app sending the earlier messages
again.** The checkpointer is the part that does this for you.

## How it works

### 1. Why `checkpointer=checkpointer` in `create_agent`?

`create_agent` builds a small **graph** (LangGraph): *call the LLM → run tools → call the LLM
again…*. While it runs, the graph keeps a **state**: the list of messages so far.

By default that state lives only **during one `invoke()`**. When `invoke()` returns, it is
thrown away. The next `/ask` starts with an empty list.

A **checkpointer** changes that. After **every step** of the graph, it saves a snapshot (a
*checkpoint*) of the state, labelled with the `thread_id`. On the next `invoke()` with the same
`thread_id`, the graph starts from the last snapshot instead of from empty.

> 🎮 **Analogy:** a save point in a video game. Without saving, every time you open the game you
> start at level 1. The checkpointer saves after every step, and the `thread_id` is the name of
> the save slot.

```python
# agent/factory.py
return create_agent(
    llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=checkpointer,   # ← save + load the messages of each thread_id
)
```

### 2. What happens inside one `/ask`

![main.py calls handle_query with the session id; the agent is built with a checkpointer and invoked with only the new message and the thread_id; inside, it loads the thread's messages, adds the question, runs, saves and returns](../../docs/assets/images/capstone/capstone-memory-cycle.svg)

1. **LOAD**: the checkpointer reads the latest snapshot of this `thread_id` from `.memory/memory.db`.
2. **ADD**: your new question is put at the end of those messages.
3. **RUN**: the normal [8-step tool call](../../docs/concepts/02-agentic-ai/02-building-blocks.md): LLM ↔ `search_codebase`. The LLM now sees the whole conversation.
4. **SAVE**: after each step, the new messages (the tool call, the chunks, the answer) are written back.
5. **RETURN**: `response["messages"][-1].content` is the answer, as before.

The code that makes step 1 possible is the `thread_id` in the config:

```python
# agent/orchestrator.py
agent_config = {"configurable": {"thread_id": thread_id}}
response = agent.invoke({"messages": [{"role": "user", "content": question}]}, agent_config)
#                                     ↑ only the NEW question            ↑ which conversation
```

> 💡 **Why does memory survive although `build_agent()` makes a new agent on every `/ask`?**
> Because the history is in the **SQLite file**, not in the agent object. That's also why we use
> `SqliteSaver`, not `InMemorySaver`: an in-memory saver would be thrown away with the agent.
> (We tested it: with `InMemorySaver` rebuilt per question, the 2nd question saw only itself.)

### 3. Sessions: which conversation is this?

A `thread_id` is just a name for one conversation. my_claude calls it a **session** and uses a
random `uuid4` as the name.

![memory.db holds one conversation per thread_id, like drawers; .memory/current_session holds the id in use; start-up, /new_session, /switch and /session](../../docs/assets/images/capstone/capstone-sessions.svg)

| Command / moment | Function (`memory/session.py`) | What it does |
|---|---|---|
| Start-up | `get_current_session()` | Reads the id in `.memory/current_session`. No file yet? Makes a new one. So after `/exit` and a restart you **continue** the last chat. |
| `/new_session` | `new_session()` | New `uuid4`, written to the file: a fresh, empty conversation. |
| `/switch <id>` | `switch_session(id)` | Writes another id to the file: go back to an old conversation. |
| `/session` | (in `main.py`) | Prints the current id, so you can copy it for `/switch` later. |

Both files live in `.memory/`, in the folder you run my_claude from (`config.yaml` →
`memory.db_path: .memory/memory.db`). `.memory/` is in `.gitignore`: your chats are not committed.

### 4. The files, in one table

| File | Job | Key line |
|---|---|---|
| `memory/short_term.py` | Opens `.memory/memory.db` and wraps it in a `SqliteSaver` | `SqliteSaver(sqlite3.connect(db_path, check_same_thread=False))` |
| `memory/session.py` | Picks the `thread_id`: read, create or switch the current session | `str(uuid.uuid4())` |
| `agent/factory.py` | Gives the checkpointer to the agent | `create_agent(..., checkpointer=checkpointer)` |
| `agent/orchestrator.py` | Tells the agent **which** conversation | `{"configurable": {"thread_id": thread_id}}` |
| `main.py` | Holds the `session_id`, handles `/new_session`, `/switch`, `/session` | `handle_query(question, session_id)` |

### We tested it

With a fake LLM (no API key needed) and the real `create_agent` + `SqliteSaver`, asking
*"what does auth service do?"* then *"what are the functions inside it?"*:

| Setup | What the LLM saw on the 2nd question |
|---|---|
| No checkpointer | `Human` (1 message: only the new question) |
| `SqliteSaver` + same `thread_id` | `Human, AI, Human` (3 messages: it knows what "it" is) |
| Checkpointer but **no** `thread_id` in the config | Crash: `ValueError: Checkpointer requires one or more of the following 'configurable' keys: thread_id, …` |
| New process, same `thread_id` | The 4 earlier messages are still there (it's on disk) |
| Different `thread_id` | 0 earlier messages: a fresh chat |
| Old messages sent again **and** a checkpointer | Stored twice: `q1, a, q1, a, q2` |

The database has two tables, `checkpoints` and `writes`. Two questions made **8** checkpoint
rows: one snapshot per step of the graph, not one per question.

## Don't forget these lines

You asked to highlight lines like `checkpointer=checkpointer` that are easy to miss. Here they
are for the whole agent. Most of them don't crash when missing: the app runs, it just behaves
wrong, which is why they're easy to forget.

![Lines that are easy to forget: checkpointer, thread_id, only the new question, SqliteSaver, check_same_thread=False, the tool docstring, system_prompt, load_dotenv, .gitignore](../../docs/assets/images/capstone/capstone-dont-forget.svg)

| Line | Where | If you forget it |
|---|---|---|
| `checkpointer=checkpointer` | `agent/factory.py` | Runs fine, but every `/ask` starts empty: follow-ups fail |
| `{"configurable": {"thread_id": ...}}` | `agent/orchestrator.py` | `ValueError` (the one that **does** crash) |
| Send **only** the new question | `agent/orchestrator.py` | Old messages stored twice; costs grow fast |
| `SqliteSaver`, not `InMemorySaver` | `memory/short_term.py` | We rebuild the agent per `/ask`, so RAM memory is lost each time |
| `check_same_thread=False` | `memory/short_term.py` | SQLite raises an error when another thread uses the connection (LangGraph can run steps in other threads) |
| The `@tool` docstring | `agent/tools.py` | The LLM reads it to decide **when** to call the tool; vague text = wrong or no tool calls |
| `system_prompt=SYSTEM_PROMPT` | `agent/factory.py` | "Always search first, cite files and lines" is gone; the LLM may answer from memory and guess |
| `load_dotenv(...)` before building the LLM | `main.py` | No API keys in the environment: OpenAI / Qdrant calls fail |
| `.memory/`, `.chromadb/`, `.env` in `.gitignore` | `.gitignore` | Your chats, your index or your keys get committed to GitHub |

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "The LLM remembers my last question" | LLMs are stateless; each call starts from zero | The app re-sends history (the checkpointer does it) |
| Adding a checkpointer but no `thread_id` | The checkpointer doesn't know which conversation to load | Always pass `{"configurable": {"thread_id": ...}}` |
| One fixed `thread_id` for everyone | Every user and every chat share one history | One id per conversation (per user, per session) |
| Sending the whole history yourself **and** using a checkpointer | Everything gets stored twice | Send only the new message |
| Thinking memory is free | Every saved message, including the 5 chunks of each search, is sent again on every `/ask` | Long chats: trim or summarize (roadmap [issue 16](roadmap.md#known-issues)) |
| `/switch` to a mistyped id | It silently starts an empty conversation | Copy the id from `/session` (roadmap issue 17) |

## Check yourself

1. Why did *"What are the functions inside it?"* fail before memory?
2. What does the checkpointer save, when, and under which name?
3. Why do we need **both** `checkpointer=` in `create_agent` and `thread_id` in `invoke`?
4. `build_agent()` makes a new agent on every `/ask`. Why does memory still work? Would it with `InMemorySaver`?
5. You `/exit` and start my_claude again. Do you continue the old chat? Which file decides?
6. Why does a long session get slower and more expensive?

<details><summary>Answers</summary>

1. Only the new question was sent. The LLM is stateless, so "it" pointed to nothing.
2. A snapshot of the messages (a checkpoint), after **every step** of the agent graph, under the `thread_id`, in `.memory/memory.db`.
3. `checkpointer=` gives the agent a place to save and load. `thread_id` says **which** conversation to load. Without the first: no memory. Without the second: `ValueError`.
4. The history is in the SQLite file, not in the agent. With `InMemorySaver` the saved messages die with the old agent, so each `/ask` would start empty (we tested it).
5. Yes. `get_current_session()` reads the id from `.memory/current_session`.
6. Every earlier message (questions, tool results with whole chunks, answers) is sent to the LLM again on every `/ask`. More tokens = slower and costlier.

</details>

---

[← Code walkthrough](code-walkthrough.md) · [Architecture](architecture.md) · [Roadmap](roadmap.md)
