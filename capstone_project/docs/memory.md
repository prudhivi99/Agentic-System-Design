# Short-term memory: how my_claude remembers the conversation

> ⏱ 25 min · Prerequisites: [Code walkthrough](code-walkthrough.md) (how `/ask` runs) and the
> theory page [Short-term memory](../../docs/concepts/04-context-engineering/02-short-term-memory.md) ·
> Files: `memory/short_term.py`, `memory/session.py`, `agent/factory.py`, `agent/orchestrator.py`, `main.py`

## In one sentence

**The LLM remembers nothing between calls, so a *checkpointer* saves every message of a
conversation in `.memory/memory.db`, under a `thread_id`, and loads them again on the next
`/ask`. When the conversation gets long, a *summarizer* squeezes the old messages into one
short summary.**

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
| `memory/short_term.py` | Builds the summarizer (see section 5) | `SummarizationMiddleware(model=..., trigger=..., keep=...)` |
| `config.yaml` | The two summary settings | `summarize_at_tokens: 4000`, `keep_last_messages: 6` |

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

### 5. Summarizing long chats: why `SummarizationMiddleware`?

#### The problem: memory has a price

Memory works by **sending the old messages again**. All of them. On every LLM call. And in
my_claude, old messages are big: every question adds **4 messages** (your question, the AI's
tool call, the tool result, the answer), and the tool result holds **5 whole code chunks**.

We measured it: 8 questions in one session, each with one search (a fake LLM, chunk sizes like
our real search results). The chart shows how many tokens the LLM receives at the start of
each question:

![Tokens per question: without summary it grows by about 2,540 per question to about 17,800 at Q8; with keep 20 it grows until Q6 and stays at about 12,800; with keep 6 it stays at about 2,960](../../docs/assets/images/capstone/capstone-stm-growth.svg)

Without a summary, the red bars never stop growing. That hurts in 4 ways:

| Problem | Why | In numbers (our test) |
|---|---|---|
| 💰 **Cost** | You pay for every token you send, on every call | 8 questions = ~160,000 tokens sent in total, vs. ~82,000 with summary (`keep 6`, summary calls included) |
| 🐢 **Speed** | The LLM must read everything before it answers | Q8 sends 7× as much as Q2 |
| 💥 **Hard limit** | gpt-4o reads at most 128,000 tokens per call | ~2,540 tokens per question → it breaks after about 50 questions |
| 😵 **Worse answers** | Old chunks about AuthService distract from today's question about billing ([lost in the middle](../../docs/concepts/04-context-engineering/01-what-is-context-engineering.md)) | More text ≠ better answers |

#### The fix: squeeze the old part, keep the new part

`SummarizationMiddleware` is a **middleware**: a small piece of code that runs **before every
LLM call** inside the agent. It looks at the messages and, if they are too big, rewrites them:

![Before each LLM call: count tokens; over 4,000? cut into old and newest messages without splitting a tool call; a small LLM call writes a summary; the old messages are replaced by it](../../docs/assets/images/capstone/capstone-stm-summarize.svg)

1. **Count** the tokens of all messages (an estimate: about 4 characters per token).
2. **Over the trigger?** `trigger=("tokens", 4000)`. If not, do nothing.
3. **Cut** the list: the newest `keep` messages stay word for word, the older ones go to the
   summary. It **never splits a tool call from its result** (an AI message that asks for a
   tool and the tool's answer must stay together, or the LLM API rejects the list). That's why,
   in the picture, 7 messages are kept instead of 6.
4. **Summarize**: one extra LLM call turns the old messages into a short summary.
5. **Replace**: the old messages are deleted and one message *"Here is a summary of the
   conversation to date: …"* is put first. This is saved in `memory.db` too, so it's
   **permanent**: the old messages are really gone, not just hidden for one call.

```python
# memory/short_term.py
SummarizationMiddleware(
    model=get_llm(),                                           # who writes the summary
    trigger=("tokens", config["memory"]["summarize_at_tokens"]),   # WHEN: over 4,000 tokens
    keep=("messages", config["memory"]["keep_last_messages"]),     # WHAT stays: the newest N
)

# agent/factory.py
create_agent(..., checkpointer=checkpointer, middleware=[middleware])   # ← plug it in
```

#### Why summarize, and not just delete old messages?

Deleting is simpler (keep the last N, drop the rest: a *sliding window*). But then the agent
forgets things you still refer to:

![Keep everything: knows the answer but is huge; delete old: forgets Q1 was about AuthService; summarize: small and still remembers](../../docs/assets/images/capstone/capstone-trim-vs-summary.svg)

| | Keep everything | Delete old (sliding window) | Summarize old + keep newest |
|---|---|---|---|
| Size | Grows forever | Small, fixed | Small, about fixed |
| Remembers Q1 was about AuthService? | ✅ | ❌ | ✅ (the gist) |
| Remembers Q1's exact code chunks? | ✅ | ❌ | ❌ (the agent can search again) |
| Extra cost | None, but every call is huge | None | One extra LLM call when it summarizes |

> 📝 **Analogy:** meeting notes. You don't replay the 2-hour recording before every meeting;
> you read one page of notes on what was decided, and you still have the last few minutes fresh.

#### ⚠️ Why `keep_last_messages` is 6, not 20 (it was 20 at first)

`keep` and `trigger` work together. The middleware can only summarize messages **older than
the newest 20**. Each question adds 4 messages, so until there are more than 20 messages
(about question 6) there is **nothing old enough** to summarize, even though the history passed
4,000 tokens at question 3. Look at the orange bars: they grow to ~12,800 tokens and stay
there, **3× the 4,000 you asked for**. And because 12,800 is always over 4,000, from then on
it runs an extra summary call on **every** LLM call.

| Setting | Summary starts at | History stays around | Summary calls (8 questions) |
|---|---|---|---|
| no summary | never | grows: ~17,800 at Q8 | 0 |
| `keep_last_messages: 20` (first version) | Q6 | ~12,800 tokens | 6 |
| `keep_last_messages: 6` (**now**) | Q2 | ~3,000 tokens | 13 |
| `keep=("tokens", 2000)` | Q2 | ~2,700 tokens | (keeps by size, not count) |

**Rule of thumb:** what you keep must be clearly **smaller** than the trigger. `keep 6` keeps the
last question and answer (with its tool call) and summarizes the rest. The price: more summary
calls (13 in 8 questions, about one or two per question), each a small extra LLM call. A cheaper
model for the summary (e.g. `gpt-4o-mini`) would cut that cost: roadmap [issue 21](roadmap.md#known-issues).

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
| `middleware=[middleware]` | `agent/factory.py` | You built the summarizer, but it never runs: history grows forever |
| `keep` much smaller than `trigger` | `config.yaml` | Summary starts late and history stays far above your limit (see section 5) |

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "The LLM remembers my last question" | LLMs are stateless; each call starts from zero | The app re-sends history (the checkpointer does it) |
| Adding a checkpointer but no `thread_id` | The checkpointer doesn't know which conversation to load | Always pass `{"configurable": {"thread_id": ...}}` |
| One fixed `thread_id` for everyone | Every user and every chat share one history | One id per conversation (per user, per session) |
| Sending the whole history yourself **and** using a checkpointer | Everything gets stored twice | Send only the new message |
| Thinking memory is free | Every saved message, including the 5 chunks of each search, is sent again on every `/ask` | Summarize old messages (section 5) |
| `keep` as big as (or bigger than) the trigger | Nothing is old enough to summarize until the history is far over the limit | Keep a few messages (`6`) or keep by tokens |
| Expecting the summary to hold every detail | A summary keeps the gist, not the exact code | Fine: the agent can search the code again |
| `/switch` to a mistyped id | It silently starts an empty conversation | Copy the id from `/session` (roadmap issue 17) |

## Check yourself

1. Why did *"What are the functions inside it?"* fail before memory?
2. What does the checkpointer save, when, and under which name?
3. Why do we need **both** `checkpointer=` in `create_agent` and `thread_id` in `invoke`?
4. `build_agent()` makes a new agent on every `/ask`. Why does memory still work? Would it with `InMemorySaver`?
5. You `/exit` and start my_claude again. Do you continue the old chat? Which file decides?
6. Why does a long session get slower and more expensive?
7. Why summarize the old messages instead of just deleting them?
8. With `summarize_at_tokens: 4000` and `keep_last_messages: 20`, why does the history stay around 12,800 tokens?

<details><summary>Answers</summary>

1. Only the new question was sent. The LLM is stateless, so "it" pointed to nothing.
2. A snapshot of the messages (a checkpoint), after **every step** of the agent graph, under the `thread_id`, in `.memory/memory.db`.
3. `checkpointer=` gives the agent a place to save and load. `thread_id` says **which** conversation to load. Without the first: no memory. Without the second: `ValueError`.
4. The history is in the SQLite file, not in the agent. With `InMemorySaver` the saved messages die with the old agent, so each `/ask` would start empty (we tested it).
5. Yes. `get_current_session()` reads the id from `.memory/current_session`.
6. Every earlier message (questions, tool results with whole chunks, answers) is sent to the LLM again on every `/ask`. More tokens = slower and costlier. That's why we summarize.
7. Deleting forgets what the chat was about ("the first service" = AuthService). A summary keeps the gist in a few hundred tokens.
8. Only messages older than the newest 20 can be summarized. 20 messages (5 questions, each with a 2,200-token tool result) are already ~12,800 tokens. Keep fewer (e.g. 6) so the kept part is smaller than the trigger.

</details>

---

[← Code walkthrough](code-walkthrough.md) · [Architecture](architecture.md) · [Roadmap](roadmap.md) · [Next: Tools →](tools.md)
