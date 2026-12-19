# 3. Long-term memory

> ⏱ 15 min · Prerequisites: [Short-term memory](02-short-term-memory.md) · [← Short-term memory](02-short-term-memory.md) · [Learning path](README.md)

## In one sentence

**Long-term memory (LTM) is what an assistant remembers _across_ chats: important facts,
preferences, past events and skills, extracted from conversations and stored in a database.**

## Why do we need it?

Short-term memory ends with the chat. Start a new chat and the assistant knows nothing about you:

```
 Chat 1 (Monday):     "I'm building an AI coding agent in Python with LangChain."
 Chat 2 (Tuesday):    "How should I add memory to it?"
                       └─ without LTM: "To what? Which language?"
                       └─ with LTM:    "For your LangChain coding agent, use a checkpointer…"
```

You can't resend every old chat (far too big), so instead you **extract the important bits once**
and keep only those.

## What to remember: 4 kinds

![Four kinds of long-term memory: preferences, facts, episodes and skills; extracted, stored and loaded into new chats](../../assets/images/04-context-engineering/ltm-types.svg)

| Kind | Also called | What it stores | Example |
|---|---|---|---|
| **Preferences / behaviour** | User preference memory | How the user likes things | "Prefers short answers with code" |
| **Facts** | Semantic memory | Things that are true about the user or their world | "Works on an AI coding agent" |
| **Events / episodes / experiences** | Episodic memory | What happened in past conversations | "Last week we fixed the BM25 tokenizer" |
| **Skills** | Procedural memory | How to do something, step by step | "To run module 04: uv sync, then…" |

## How it works: extract → store → load

```
 1. EXTRACT  during or after a chat, an LLM pulls out memories
             (structured output, like Graph RAG's facts)
 2. STORE    save them in a database, keyed by user
             (a key-value store, SQL, a vector DB, or a graph)
 3. LOAD     at the start of a new chat, find the relevant memories
             and add them to the context (often via semantic search)
```

This is RAG again, but over **memories about the user** instead of documents. Everything from the
RAG pages applies: selection (only the relevant memories), ordering, and evaluation.

In LangChain/LangGraph, long-term memory lives in a **store** (e.g. `InMemoryStore`, or a database
in production) passed to the agent with `create_agent(..., store=...)`. Short-term memory uses the
**checkpointer** ([previous page](02-short-term-memory.md#where-to-keep-the-history-ram-or-persistence)).

## STM and LTM together

| | Short-term memory | Long-term memory |
|---|---|---|
| Scope | One chat / thread | All chats of a user |
| What | Raw messages (maybe summarized) | Extracted facts, preferences, episodes, skills |
| Stored by | Thread id | User id |
| Lifetime | Until the chat ends (or is deleted) | Until it's updated or pruned |
| In LangGraph | Checkpointer | Store |

Both can be kept in **RAM** (fast, lost on restart) or **persisted** (SQLite, Postgres, vector DB…).

## Keep it clean: pruning

Long-term memory lasts, so bad memories last too:
- **Stale:** "uses gpt-4o-mini" (they switched models months ago).
- **Wrong:** an extraction mistake, now repeated in every chat.
- **Duplicates:** the same fact saved 10 times.

Update, merge and delete memories ([pruning](01-what-is-context-engineering.md#the-5-techniques)),
and let users see and remove what's remembered about them.

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "Long-term memory = saving all old chats" | Too big to resend. Extract the important facts and save those. |
| "Remember everything" | Only what will help later. Noise in memory = noise in every future context. |
| "Memories never change" | Preferences and facts go out of date. Update and prune them. |
| "LTM is a different technology from RAG" | It's mostly RAG over memories: extract, store, retrieve the relevant ones. |

## Check yourself

<details>
<summary>1. "Last month the user asked about the RAPTOR paper." Which kind of memory is that?</summary>

Episodic memory: an event or experience from a past conversation.
</details>

<details>
<summary>2. Why not just load all of a user's old chats into a new chat?</summary>

It wouldn't fit, would be slow and costly, and the important parts would get lost in the middle.
Extract key memories instead and load only the relevant ones.
</details>

<details>
<summary>3. Short-term memory is stored by thread id. What is long-term memory stored by?</summary>

By user id (or another key that lasts across chats), so any new thread of that user can load it.
</details>

---

[← Short-term memory](02-short-term-memory.md) · [Back to learning path](README.md) · Try it: [module 06](../../../modules/06-memory/README.md) · Next: [LLMOps →](../05-llmops/README.md)
