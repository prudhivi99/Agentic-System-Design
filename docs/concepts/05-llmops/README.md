# LLMOps: learning path

> Course section 4 ([roadmap](../../course-roadmap.md)). **Read in order.** Prerequisites: the
> [agent loop](../02-agentic-ai/01-what-is-an-agent.md) and the
> [8-step tool call](../02-agentic-ai/02-building-blocks.md).

LLMOps = everything you need to run an LLM app **for real**, not only on your laptop: seeing what
it does (tracing), measuring it (evals), controlling cost, and shipping new versions safely.
This path starts with the first one you'll need: **tracing**.

```mermaid
flowchart LR
    A["1. Tracing: LangSmith vs. Langfuse"] --> B["more pages as the course goes on"]
```

| # | Page | You will learn | Time |
|---|---|---|---|
| 1 | [Tracing](01-tracing.md) | What a trace and a span are; LangSmith (cloud) vs. Langfuse (open source, can run locally). | 15 min |

## The whole idea on one page

![A trace of one /ask: the agent run, two LLM calls and one tool call, each with its input, output, time and tokens](../../assets/images/05-llmops/trace-tree.svg)

**An agent makes many hidden steps. A trace records every one of them, so you can see why it
answered what it answered.**

## Self-check before moving on

- [ ] What is a trace, and what is a span?
- [ ] Why can't `print()` replace tracing in an agent?
- [ ] Where do LangSmith traces go? Where can Langfuse traces go?
- [ ] When would a company choose self-hosted Langfuse?
