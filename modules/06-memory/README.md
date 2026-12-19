# Module 06 – Memory (stateless vs. short-term memory)

> Theory first: [What is an LLM? § it remembers nothing](../../docs/concepts/00-ai-basics/01-what-is-an-llm.md#4-it-remembers-nothing-between-calls)
> and [Short-term memory](../../docs/concepts/04-context-engineering/02-short-term-memory.md).
> The capstone's version of this (saved to SQLite, summarized when long): [my_claude memory](../../capstone_project/docs/memory.md).

## 1. What problem does this solve?

An LLM forgets everything between calls. Without memory, a chat can't answer a follow-up like
"what's my name?" or "what are the functions inside **it**?". These two scripts show the
problem, then the simplest fix.

## 2. Key concepts (in my own words)

<!-- ✍️ TODO (you): explain each in one line, without looking at the docs. -->
- **Stateless**: TODO
- **Short-term memory**: TODO
- **Why the history list grows, and why that becomes a problem**: TODO

## 3. Architecture diagram

```
 1_stateless.py                         2_stm_ram.py
 ──────────────                         ────────────
 each call sends:                       each call sends:
   [system, NEW message]                  [system, msg 1, reply 1, msg 2, reply 2, …, NEW message]
        │                                      │            ▲
        ▼                                      ▼            │ append question + reply
       LLM  → forgets                         LLM  ─────────┘ to `history` (a Python list)
```

| | `1_stateless.py` | `2_stm_ram.py` |
|---|---|---|
| Sent on each call | System prompt + the new message | System prompt + **the whole chat so far** |
| Follow-up questions | ❌ "What's my name?" → it can't know | ✅ It sees the earlier messages |
| Where the history lives | Nowhere | A Python list in RAM |
| After a restart | — | ❌ Gone (RAM is cleared) |
| Cost per call | Small, always the same | Grows with every message |

## 4. How to run

Both need `OPENAI_API_KEY` in `.env` (see [setup](../../docs/setup/environment.md)). Type `exit` to quit.

```bash
uv run modules/06-memory/1_stateless.py
```

```bash
uv run modules/06-memory/2_stm_ram.py
```

In `2_stm_ram.py`, type `/history` to see every message that gets sent on the next call.

## 5. What I tried / experiments

<!-- ✍️ TODO (you): run each one and fill in what happened. -->

| Experiment | Change | Result |
|---|---|---|
| Say "My name is Sam", then ask "What's my name?" | `1_stateless.py` | TODO |
| The same two messages | `2_stm_ram.py` | TODO |
| Chat for 10 turns, then type `/history` | `2_stm_ram.py` | TODO: how many messages are sent now? |
| Restart `2_stm_ram.py` and ask "What's my name?" | | TODO |

## 6. What went wrong & how I fixed it

<!-- ✍️ TODO (you) -->

## 7. Questions I still have

<!-- ✍️ TODO (you). Some to start with: what happens when the history is bigger than the
context window? How does my_claude keep memory after a restart? -->

## 8. How this could be used in my final project

my_claude already uses the "save and re-send" idea, but saves to **SQLite** (survives restarts)
and **summarizes** old messages when the chat passes 4,000 tokens. See
[my_claude memory](../../capstone_project/docs/memory.md).

<!-- ✍️ TODO (you): one line on what you'd add next (e.g. long-term memory of preferences). -->
