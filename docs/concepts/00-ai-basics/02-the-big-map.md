# 2. The big map: four gaps, and what fills them

> ⏱ 10 min · Prerequisites: [What is an LLM?](01-what-is-an-llm.md) · [← What is an LLM?](01-what-is-an-llm.md) · [Learning path](README.md) · [Next: RAG →](../01-rag/README.md)

## In one sentence

**An LLM alone can't see your data, can't remember, can't act, and can't prove it's right;
RAG, memory, tools/agents and evals each fill one of those gaps, and a real app (like our
my_claude) uses all four.**

## Why do we need it?

This repo has many topics: RAG, BM25, graphs, agents, MCP, memory, tracing… Without a map, it
looks like a pile of unrelated tricks. With the map, each one has a clear job: **it fills one
gap of the LLM**. When you're lost on any page, come back here and ask "which gap is this?"

## How it works

### The four gaps

![The LLM in the middle only reads text in and writes text out. Gap 1, it doesn't know your data: RAG. Gap 2, it forgets everything: memory. Gap 3, it can't do anything: tools and agents. Gap 4, you can't see if it works: evals and tracing](../../assets/images/00-ai-basics/llm-gaps.svg)

| Gap | Example of the problem | The fix, in one line | Learn it | Try it | In my_claude |
|---|---|---|---|---|---|
| **1. Doesn't know your data** | "How many tasks can a free user create?" → it guesses | **RAG**: search your data, put the best pieces in the prompt | [RAG](../01-rag/README.md), [Graph RAG](../03-graph-rag/README.md) | [modules 01–05](../../../modules/README.md) | `search_codebase` over Qdrant |
| **2. Forgets everything** | "What are the functions inside **it**?" → "inside what?" | **Memory**: the app saves the chat and re-sends it (summarized when long) | [Context engineering](../04-context-engineering/README.md) | [module 06](../../../modules/06-memory/README.md) | SQLite checkpointer + summary |
| **3. Can't do anything** | "Fix the bug in billing.py" → it only *describes* a fix | **Tools + agents**: the LLM asks, the app runs `read_file`, `write_file`… in a loop | [Agentic AI](../02-agentic-ai/README.md) (incl. MCP) | [module 01](../../../modules/01-rag/README.md) is already an agent | 8 own tools + 40 MCP tools |
| **4. Can't see if it works** | A change "feels better", but broke 3 other questions | **Evals + tracing**: a fixed test set with scores; a record of every step | [RAG pages 12–15](../01-rag/12-why-evaluation-metrics.md), [LLMOps](../05-llmops/README.md) | `2_eval_rag.py` in module 01 | Phase 7 (planned) |

### How the four work together: one question in my_claude

Here's how all four gaps get filled in our capstone, for one question:

```
 You: "/ask what does auth service do?"
   │
   ├─ gap 2 (memory)  the app loads the chat so far and sends it along
   ├─ gap 3 (tools)   the LLM asks for search_codebase("AuthService login")  ← an agent decides
   ├─ gap 1 (RAG)     the app searches the code index, returns the top 5 chunks
   │                  the LLM writes the answer from those chunks, with file names
   ├─ gap 2 (memory)  the app saves question + answer for the next question
   └─ gap 4 (evals)   (planned) test questions with known answers check it still works
```

The full animated version, step by step: [my_claude architecture](../../../capstone_project/docs/architecture.md#the-whole-system-in-one-picture).

### In what order should I learn them?

```
 0. AI basics (you are here)
 1. RAG ─────────► run modules 01–04 ──► Graph RAG + module 05      (gap 1, and the start of gap 4)
 2. Agents (incl. MCP)                                              (gap 3)
 3. Context engineering: memory ──► module 06                       (gap 2)
 4. LLMOps: tracing                                                 (gap 4)
 5. Capstone: my_claude puts all four together
```

RAG comes first because it's the most common real-world need, and because our RAG modules are
already small agents, which makes the agent pages easier.

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "A bigger, newer model fixes all of this" | A better model is still stuck with the same four gaps | Add the missing piece (RAG, memory, tools, evals) |
| "RAG makes the model smarter" | RAG doesn't change the model; it changes **what's in the prompt** | Think "open-book exam", not "more studying" |
| Using an agent for everything | Agents are slower, cost more and are harder to test | A fixed workflow when the steps are always the same ([use cases](../02-agentic-ai/04-use-cases.md)) |
| Skipping evals ("it worked when I tried it") | One good answer says nothing about the next 50 | A golden dataset you re-run after every change |
| Memorizing tool names before the ideas | Libraries change every few months; the four gaps don't | Learn the gap first, then the tool |

## Check yourself

1. Name the four gaps of an LLM, and the fix for each.
2. Your chatbot forgets the user's name between questions. Which gap? Where do you learn the fix?
3. Your agent must create a Jira ticket. Which gap?
4. "Let's use RAG so the model learns our codebase." What's wrong with that sentence?
5. Why isn't "use a bigger model" a fix for any of the four gaps?

<details>
<summary>Answers</summary>

1. Doesn't know your data → RAG. Forgets everything → memory. Can't do anything → tools and
   agents. Can't see if it works → evals and tracing.
2. Gap 2, memory: [context engineering](../04-context-engineering/README.md) and module 06.
3. Gap 3: a tool (for example a Jira MCP server) that the agent can call.
4. RAG doesn't teach the model anything. For each question it **looks up** the right pieces of
   the codebase and puts them in the prompt. The model itself never changes.
5. A bigger model still only reads the context window, still forgets between calls, still
   can't act without an app, and still can't prove it's right.

</details>

---

[← What is an LLM?](01-what-is-an-llm.md) · [Back to learning path](README.md) · [Next: RAG →](../01-rag/README.md)
