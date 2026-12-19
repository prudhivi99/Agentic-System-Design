# 1. Tracing: see every step your agent takes

> ⏱ 15 min · Prerequisites: [the 8-step tool call](../02-agentic-ai/02-building-blocks.md) · [← Learning path](README.md)

## In one sentence

**Tracing records every step of every run of your agent (each LLM call, each tool call, with
inputs, outputs, time and tokens) so you can look back and see exactly what happened.**

## Why do we need it?

Ask our capstone: *"How does the app stop a user from creating too many tasks?"*. It answers
wrongly. **Why?** There are many places it could have gone wrong:

1. The LLM didn't call `search_codebase` at all and guessed.
2. It called it, but with bad search words (`query="users"`).
3. The search worked, but the 5 chunks it got back were the wrong ones.
4. The chunks were right, but the LLM misread them.

From the outside you only see the **question** and the **answer**. Everything in between is
hidden. And an agent is not the same every time: run the same question twice and it may take
different steps.

| Without tracing | With tracing |
|---|---|
| Guess which step failed | Open the run and **see** each step |
| Add `print()` everywhere, run again, hope it fails the same way | Every run is already recorded, including the one that failed yesterday |
| "It's slow" | "LLM call 2 takes 2.4 s; the search takes 0.5 s" |
| "It's expensive" | "Most tokens go to the 5 chunks we send in step 6" |

> 💡 Tracing is like the [breakpoints](../../../capstone_project/docs/code-walkthrough.md) we used to
> step through `main.py`, but **recorded automatically for every run**, so you can look later.

## How it works

### Trace and span

- A **trace** = one whole run (one `/ask`).
- A **span** = one step inside it (one LLM call, one tool call, one search). Spans can contain
  spans, so a trace is a **tree**.

![A trace of one /ask: the agent run contains LLM call 1, the search_codebase tool with its retrieve step inside, and LLM call 2; each has time and tokens](../../assets/images/05-llmops/trace-tree.svg)

Look at how the tree follows the [8-step tool call](../02-agentic-ai/02-building-blocks.md):
**LLM call 1** = steps 2–3, the **tool** span = steps 4–5, **LLM call 2** = steps 6–7.

Each span stores:

| Field | Example |
|---|---|
| Input | the messages sent to the LLM, or the tool's arguments (`query="task limit check"`) |
| Output | the LLM's reply, or the 5 chunks |
| Time | 0.6 s |
| Tokens and cost | 3,100 tokens |
| Errors | the exception, if the step failed |

> The times and token numbers in the picture are an example to show the idea, not a measurement.

### How does the code send traces?

You don't write the trace yourself. LangChain (which our capstone uses) has **callbacks**: hooks
that fire at the start and end of every LLM call and tool call. A tracing tool plugs into those
hooks and sends each span to a server, where you see them in a web dashboard.

```mermaid
flowchart LR
    A["Your agent code<br/>(LangChain)"] -- "callbacks send<br/>each span" --> B["Tracing server"]
    B --> C["Web dashboard:<br/>you click through runs"]
```

### LangSmith vs. Langfuse

The two tools you'll meet most. Both do the job; the big difference is **where your traces are
stored**.

![LangSmith sends traces over the internet to LangChain's cloud; Langfuse is open source and can run in Docker on your own machine, so the data never leaves it](../../assets/images/05-llmops/langsmith-vs-langfuse.svg)

| | **LangSmith** | **Langfuse** |
|---|---|---|
| Made by | The LangChain team | An open-source project |
| Where traces go | Their cloud (you look at them on the web) | **Your own** machine or server (self-hosted), or their cloud |
| Setup | Set 2 environment variables: `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` | Start it with Docker, then pass its callback handler to the agent |
| Security | Your prompts, code and answers leave your machine | Self-hosted: data never leaves your network, **more secure** |
| Works with LangChain | Built in: no code change | Through a callback handler |
| Best for | Learning, side projects, quick start | Banks, health, company code: anything that must stay private |

> ⚠️ Both also have the other option for companies (LangSmith can be self-hosted on a paid plan;
> Langfuse has a cloud version). "LangSmith = web, Langfuse = local" is the **usual** way people
> use them, not a hard rule.

### In our repo

Both `.env` files already have the LangSmith switches:

```bash
LANGSMITH_TRACING="true"     # turn it on
LANGSMITH_API_KEY=...        # from smith.langchain.com
LANGSMITH_PROJECT=my-claude  # capstone only: the project name in the dashboard
```

Because the capstone uses LangChain, setting these is enough: every `/ask` shows up as a trace.
Note that `capstone_project/.env.example` has `LANGSMITH_TRACING=true` already, so if you leave
the key empty, set it to `false` to avoid warnings.

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "I'll add tracing later, when it's in production" | The hardest bugs show up while you build | Turn tracing on from the first agent run |
| Only looking at the final answer | The bug is usually in a middle step | Open the tool span: check the search words and the chunks |
| Sending private code or customer data to a cloud tracer | Traces contain **everything**: prompts, code, answers | For private data, self-host (Langfuse) or hide sensitive fields |
| Committing the API key | Anyone can then use your account | Keys live in `.env`, never committed |
| Confusing tracing with evals | Tracing shows **what happened**; evals measure **how good** it was | Use both: traces to debug, evals to score |

## Check yourself

1. What is the difference between a trace and a span?
2. Our agent gives a wrong answer. Which span would you open first, and what would you look for?
3. Why does LangSmith need no code change in our capstone?
4. A bank wants to trace an agent that reads customer statements. LangSmith cloud or self-hosted Langfuse? Why?
5. Tracing or evals: which one tells you the answer was 80% correct over 50 questions?

<details><summary>Answers</summary>

1. A **trace** is one whole run (one `/ask`). A **span** is one step inside it (an LLM call, a
   tool call). Spans nest, so a trace is a tree.
2. The `search_codebase` tool span: check the search words the LLM chose and whether the 5
   chunks that came back contain the right code.
3. The capstone uses LangChain, which sends traces to LangSmith automatically when
   `LANGSMITH_TRACING=true` and a key are set.
4. Self-hosted Langfuse: the statements never leave the bank's own servers.
5. **Evals.** Tracing shows what happened in each run; evals score many runs.

</details>

---

[← Learning path](README.md) · Next: [the capstone, my_claude →](../../../capstone_project/README.md)
