# 1. What is context engineering?

> ⏱ 15 min · Prerequisites: [Tokens](../01-rag/04-chunk-size-and-k.md#-k-chunk-size-and-tokens-are-not-the-same-thing), [What is an agent?](../02-agentic-ai/01-what-is-an-agent.md) · [← Learning path](README.md) · [Next: Short-term memory →](02-short-term-memory.md)

## In one sentence

**Context engineering is deciding what goes into the LLM's context window, how much of it, and in
what order, so the LLM has everything it needs and nothing that distracts it.**

## Why do we need it?

The **context window** is everything the LLM sees in one call. It's not just your question:

![The context window holds the system prompt, tools, memory, retrieved documents and the user query](../../assets/images/04-context-engineering/context-window.svg)

```
 Context = system prompt + user query + conversation history (memory) + tools + retrieved docs + …
```

In our modules, the system prompt is "You are a senior engineer…", the tool is `search_codebase`,
and the retrieved chunks come from RAG. All of it shares one box, and that box has three problems:

| Problem | What happens | Example |
|---|---|---|
| **1. Limited size** | The window has a maximum (e.g. 128,000 tokens). Anything beyond it doesn't fit. | A 2-hour chat plus 50 chunks plus 20 tool descriptions |
| **2. Lost in the middle** | Even when it fits, the LLM uses the middle of a long context worst. | The right chunk at position 25 of 50 gets overlooked |
| **3. Cost, latency, computation** | Every token is paid for, and longer prompts are slower to process. | Resending a 50,000-token history on every message |

### Lost in the middle

![A U-shaped curve: the start and end of a long prompt are used well, the middle is often missed](../../assets/images/04-context-engineering/lost-in-the-middle.svg)

Research (*"Lost in the Middle: How Language Models Use Long Contexts"*, 2023) found a **U-shape**:
LLMs use information at the **start** of a long prompt well (the **primacy effect**) and at the
**end** well (the **recency effect**), but often miss what's in the **middle**.

Why it happens isn't fully settled; researchers link it to how models are trained and how the
transformer's attention works. The practical lesson is clear, though: **put the most important
information first or last, and keep the context short.**

> 💡 You've met this before: it's one reason [chunk order and `k`](../01-rag/14-retrieval-metrics.md#why-hit-rate-isnt-enough)
> matter, and why a reranker that puts the best chunk first helps.

## The 5 techniques

![Five context engineering techniques: expansion, selection, compression, pruning, ordering](../../assets/images/04-context-engineering/context-techniques.svg)

| # | Technique | What it does | Example in our repo |
|---|---|---|---|
| 1 | **Expansion** | **Add** information the LLM is missing | RAG retrieves chunks; memory adds earlier facts; a tool adds live data |
| 2 | **Selection** | **Pick** only what's relevant | Top `k` chunks instead of the whole codebase; only the tools this question needs |
| 3 | **Compression** | **Shrink** what you keep | Summarize a long chat history; shorten long tool outputs |
| 4 | **Pruning** | **Remove** what's bad | Duplicates, stale or outdated data, irrelevant old messages |
| 5 | **Ordering** | **Arrange** it | Best chunk first (reranking); key instructions at the start or end |

These pull in opposite directions: **expansion** adds, while **selection, compression and
pruning** cut. Good context engineering balances them:

```
 Goal: the SMALLEST context that still contains EVERYTHING the LLM needs, in the BEST order.
```

### You've already done context engineering

| What you did | Technique |
|---|---|
| RAG instead of pasting the whole codebase | Expansion + selection |
| Tuning `k` and `chunk_size` | Selection |
| Hybrid search, reranking (RRF puts the best first) | Selection + ordering |
| Module 04's call limits (max 5 LLM calls) | Keeps the context from growing forever |
| Module 05 capping graph facts at 150 | Pruning |

## With vs. without context engineering

| | Without | With |
|---|---|---|
| What's sent | Everything you have | Only what this question needs |
| Size | Grows until it breaks | Kept small on purpose |
| Important info | Can sit in the middle, overlooked | Placed first or last |
| Cost per message | Keeps rising in long chats | Roughly stable |

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "Bigger context windows solve this" | Even a huge window costs more, is slower, and still loses the middle. |
| "Context = the user's question" | It's everything: system prompt, tools, history, retrieved docs and the question. |
| "More information = better answers" | Irrelevant or stale information distracts the LLM and can make answers worse. |
| "Order doesn't matter" | The start and end are used best; the middle is easy to miss. |

## Check yourself

<details>
<summary>1. List four things that go into the context window besides the user's question.</summary>

System prompt, tool descriptions, conversation history (memory), retrieved documents (RAG). Also
tool results and examples.
</details>

<details>
<summary>2. You have 40 chunks; the most important one is #20. What does "lost in the middle" suggest you do?</summary>

Send fewer chunks (selection), and put the most important one first or last (ordering), e.g.
with a reranker.
</details>

<details>
<summary>3. Removing duplicate and outdated messages from the history is which technique?</summary>

Pruning.
</details>

---

[← Learning path](README.md) · [Next: Short-term memory →](02-short-term-memory.md)
