# Context engineering: learning path

> Course section 2 ([roadmap](../../course-roadmap.md)). **Read in order.** Prerequisites: the
> [RAG learning path](../01-rag/README.md) (Part A) and [What is an agent?](../02-agentic-ai/01-what-is-an-agent.md).

```mermaid
flowchart LR
    A["1. What is context engineering?"] --> B["2. Short-term memory"] --> C["3. Long-term memory"]
```

| # | Page | You will learn | Time |
|---|---|---|---|
| 1 | [What is context engineering?](01-what-is-context-engineering.md) | The context window, "lost in the middle", and the 5 techniques: expansion, selection, compression, pruning, ordering. | 15 min |
| 2 | [Short-term memory](02-short-term-memory.md) | LLMs are stateless; chat history per thread; RAM vs. persistence; sliding window, summarizing, RAG over history. | 20 min |
| 3 | [Long-term memory](03-long-term-memory.md) | Memory across chats: preferences, facts, episodes, skills; extract → store → load. | 15 min |

## The whole idea on one page

![The context window holds the system prompt, tools, memory, retrieved documents and the user query, and has a fixed size](../../assets/images/04-context-engineering/context-window.svg)

**Context engineering** = deciding **what** goes into the LLM's context window, **how much**, and
**in what order**, so the LLM gets everything it needs and nothing it doesn't.

## Self-check before moving on

- [ ] What goes into the context window, besides the user's question?
- [ ] What is "lost in the middle", and how do you work around it?
- [ ] Name the 5 context techniques with one example each.
- [ ] Why do LLMs "forget" between calls, and how does an app give them memory?
- [ ] What's the difference between short-term and long-term memory?
- [ ] Sliding window vs. summarizing: what does each lose?
