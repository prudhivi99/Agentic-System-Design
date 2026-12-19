# AI basics: learning path (start here if AI is new to you)

> **No AI knowledge needed.** Two short pages: what an LLM is, and the map of everything else in
> this repo. After these, every other page will make sense.

```mermaid
flowchart LR
    A["1. What is an LLM?"] --> B["2. The big map"]
    B --> C["Next: RAG learning path"]
```

| # | Page | You will learn | Time |
|---|---|---|---|
| 1 | [What is an LLM?](01-what-is-an-llm.md) | Next-piece prediction, tokens, the context window, messages, why it forgets, why it makes things up, calling it from code. | 15 min |
| 2 | [The big map](02-the-big-map.md) | The four gaps of an LLM (your data, memory, actions, testing) and which topic fills each. | 10 min |

## The whole idea on one page

```
                     ┌───────────────────────────────┐
 your data? ──RAG──► │                               │ ◄──memory── the chat so far
                     │   LLM: text in → text out     │
 do things? ─tools─► │   (guesses the next token)    │ ◄──evals─── does it work?
                     └───────────────────────────────┘
```

**An LLM only continues text. RAG, memory, tools and evals are how an app makes it useful.**

## Self-check before moving on

- [ ] What does an LLM actually do, in one sentence?
- [ ] What is a token? Name two things measured in tokens.
- [ ] What is the context window, and what's not in it?
- [ ] Who remembers the chat: the model or the app?
- [ ] Name the four gaps and the fix for each.
