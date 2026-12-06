# Module 01 – RAG (Retrieval-Augmented Generation)

> 📚 **New to RAG? Read the [RAG learning path](../../docs/concepts/01-rag/README.md) first**
> (6 short pages: why RAG, chunking, embeddings, chunk size and k, when to use it, testing).
> Then come back here to run the code. It's fine if not everything clicks yet; running the
> experiments is what makes it stick.

> 🧩 **How this module differs from the others, step by step:** [modules/README](../README.md).

## 1. What problem does this solve?

An LLM doesn't know about *my* code or documents. RAG finds the most relevant pieces of my
data **by meaning** and puts them in the prompt, so the LLM answers from real sources
instead of guessing.

In this exercise the "data" is a small codebase (`sample_data/sample_project`, a
task-management app), and an agent answers questions about it.

> ✍️ TODO (in my own words): why can't the LLM just answer from its training data here?

## 2. Key concepts (in my own words)

- **Document**: one file loaded from disk, plus metadata (`source` = file path).
- **Chunking**: splitting documents into small pieces (`CHUNK_SIZE = 256` characters,
  32 overlap). The Python-aware splitter tries `class` / `def` boundaries first, but only
  top-level ones: methods inside classes are split at blank lines instead
  ([why](../../docs/concepts/01-rag/02-chunking.md#-a-real-surprise-in-our-code)).
- **Embedding**: turning a chunk into a vector of numbers that captures its meaning
  (model: `all-MiniLM-L6-v2`, runs locally, no API key).
- **Vector store**: a database that finds the chunks whose vectors are closest to the
  question's vector (here: Chroma, in memory).
- **Retriever tool**: wraps the vector store as a tool (`search_codebase`) the agent can call.
- **Agent**: the LLM (`gpt-4o-mini`) decides when to call the tool, reads the results,
  then answers. This is **agentic RAG**.

> ✍️ TODO: rewrite these in your own words once you've run the script.

## 3. Architecture diagram

```
 OFFLINE (at startup)
 ────────────────────
 sample_project/*.py ─► load_codebase() ─► chunk_code() ─► embed ─► Chroma (in memory)
   (13 files)             Documents          ~256-char        MiniLM
                                             chunks

 ONLINE (each question)
 ──────────────────────
 You: "How does billing limit tasks?"
        │
        ▼
   ┌──────────┐  search_codebase("billing task limit")  ┌────────┐
   │  Agent   │ ──────────────────────────────────────► │ Chroma │
   │gpt-4o-mini│ ◄────────────────────────────────────── │ top k=5│
   └──────────┘        5 most similar chunks            └────────┘
        │
        ▼
   Answer citing file + function names
```

## 4. How to run

From the repo root (setup: [docs/setup/environment.md](../../docs/setup/environment.md)):

```bash
uv run modules/01-rag/1_semantic_rag.py
```

Point it at another codebase:

```bash
uv run modules/01-rag/1_semantic_rag.py --repo /path/to/other/repo
```

Questions to try:
- How does a user log in?
- What happens when a task is completed?
- Which plan tiers exist and what are their limits?
- Who is allowed to see the system report?

Run the fixed test questions (see [test_cases.md](test_cases.md)) and see what was retrieved:

```bash
uv run modules/01-rag/2_eval_rag.py --save                     # baseline
uv run modules/01-rag/2_eval_rag.py --chunk-size 512 --save    # one change per run
uv run modules/01-rag/2_eval_rag.py --retrieval-only           # free, no LLM call
```

## 5. What I tried / experiments

Test questions, expected answers and what to observe: [test_cases.md](test_cases.md).
Why chunk size and k trade off: [Chunk size and k](../../docs/concepts/01-rag/04-chunk-size-and-k.md).

| Experiment | Change | Result |
|---|---|---|
| Chunk size | `CHUNK_SIZE` 256 → 512 / 1024 | ✍️ TODO |
| Number of results | `k` 5 → 2 / 10 | ✍️ TODO |
| Embedding model | `all-MiniLM-L6-v2` → another model | ✍️ TODO |
| Question wording | exact function name vs. plain English | ✍️ TODO |

## 6. What went wrong & how I fixed it

✍️ TODO

## 7. Questions I still have

- Code has exact names (function, class). When is plain `grep` better than semantic search?
  (See [When to use RAG](../../docs/concepts/01-rag/05-when-to-use-rag.md).)
- Would custom separators (`"\n    def "`) give better chunk hits than the default ones?
- What happens when a function is split across two chunks? (Test it: T5, T6 in [test_cases.md](test_cases.md).)
- ✍️ TODO

## 8. How this could be used in my final project

✍️ TODO
