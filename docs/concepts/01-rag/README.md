# RAG: learning path

> **Never heard of an LLM or a token?** Read [AI basics](../00-ai-basics/README.md) first (2 short pages).
>
> **New here? Read the pages in this order.** Each page builds on the one before.
> You don't need to understand everything the first time. Run the code, then come back.
> It gets clearer every time.

The path has **four parts**. Part A teaches the basics with module 01. Part B improves
*how* chunks are found, one module per idea. Part C maps the advanced patterns. Part D shows
how to *measure* all of it.

```mermaid
flowchart TB
    subgraph A["Part A · RAG basics"]
        direction LR
        A1["1. Why RAG?"] --> A2["2. Chunking"] --> A3["3. Embeddings"] --> A4["4. Chunk size and k"] --> A5["5. When to use RAG"] --> A6["6. Testing"] --> M1["Module 01"]
    end
    subgraph B["Part B · Better retrieval"]
        direction LR
        B7["7. AST chunking"] --> M2["Module 02"] --> B8["8. Lexical and BM25"] --> M3["Module 03"] --> B9["9. Semantic vs. lexical"] --> B10["10. Hybrid RAG"] --> M4["Module 04"]
    end
    subgraph C["Part C · Advanced patterns"]
        direction LR
        C11["11. Advanced RAG patterns"]
    end
    subgraph D["Part D · Measuring RAG"]
        direction LR
        D12["12. Why metrics"] --> D13["13. Golden dataset"] --> D14["14. Retrieval metrics"] --> D15["15. Generation metrics"]
    end
    A --> B --> C --> D
```

### Part A · RAG basics

| # | Page | You will learn | Time |
|---|---|---|---|
| 1 | [Why RAG?](01-why-rag.md) | The problem RAG solves. With vs. without RAG. | 10 min |
| 2 | [Chunking](02-chunking.md) | Why documents are cut into pieces, and how. | 10 min |
| 3 | [Embeddings and vector search](03-embeddings.md) | How text becomes numbers, and how "search by meaning" works. | 15 min |
| 4 | [Chunk size and k](04-chunk-size-and-k.md) | The two main knobs. What happens in each combination. How to choose. | 15 min |
| 5 | [When to use RAG](05-when-to-use-rag.md) | When RAG is the right tool, when it isn't, and real use cases. | 15 min |
| 6 | [Testing a RAG system](06-evaluating-rag.md) | How to prove a change made things better, not just different. | 10 min |
| | **Code:** [module 01 – semantic RAG](../../../modules/01-rag/README.md) | Run it, then do the chunk size and k experiments. | |

### Part B · Better retrieval

| # | Page | You will learn | Time |
|---|---|---|---|
| 7 | [Chunking code with AST](07-chunking-code-with-ast.md) | Cut code into whole classes and functions, and what that still misses. | 15 min |
| | **Code:** [module 02 – AST chunking](../../../modules/02-semanticrag-with-ast/README.md) | | |
| 8 | [Lexical search and BM25](08-lexical-search-and-bm25.md) | Keyword search: tokenizing, the inverted index, and how BM25 scores. | 15 min |
| | **Code:** [module 03 – lexical RAG](../../../modules/03-lexicalrag/README.md) | | |
| 9 | [Semantic vs. lexical](09-semantic-vs-lexical.md) | Which search wins which questions, a quick rule to choose, and one small example with all three searches. | 15 min |
| 10 | [Hybrid RAG](10-hybrid-rag.md) | An architecture that combines several retrievers; merging with (weighted) RRF. | 15 min |
| | **Code:** [module 04 – hybrid RAG](../../../modules/04-hybridrag/README.md) | | |

### Part C · Advanced patterns

| # | Page | You will learn | Time |
|---|---|---|---|
| 11 | [Advanced RAG patterns](11-advanced-rag-patterns.md) | "One extra step = a new kind of RAG": RAPTOR, HyDE, reranking, Corrective RAG, Self-RAG, and how to debug wrong answers. | 20 min |

### Part D · Measuring RAG

| # | Page | You will learn | Time |
|---|---|---|---|
| 12 | [Evaluation metrics: why and what](12-why-evaluation-metrics.md) | Why numbers beat opinions; where eval fits (outside the pipeline) and when it runs; which metric points to which layer. | 15 min |
| 13 | [The golden dataset](13-golden-dataset.md) | The "answer key" every metric needs: fields, question types, size, and how it grows. | 15 min |
| 14 | [Retrieval metrics](14-retrieval-metrics.md) | Precision, recall, @K, hit rate, MRR, NDCG, with real numbers from our code. | 25 min |
| 15 | [Generation and end-to-end metrics](15-generation-metrics.md) | Faithfulness, answer relevancy, correctness, and the full cheat sheet. | 15 min |

## Types of RAG at a glance

There are many "kinds of RAG", but most names describe just one of three things: where the
knowledge is **stored and searched**, how searches are **combined**, or an **extra step** added to
the same pipeline.

![Types of RAG grouped three ways: by storage and search, by combining them, and by an extra step](../../assets/images/01-rag/types-of-rag.svg)

| Group | Types | Where to read |
|---|---|---|
| By storage / search | Semantic (dense), lexical (sparse), graph, SQL, web | Pages [8](08-lexical-search-and-bm25.md)–[9](09-semantic-vs-lexical.md), [Graph RAG](../03-graph-rag/README.md) |
| Combining them | Hybrid, agentic | Page [10](10-hybrid-rag.md), [Agentic RAG](../02-agentic-ai/03-agentic-rag.md) |
| By an extra step | HyDE / query transformation, RAPTOR, reranking, Corrective / Self-RAG, validation | Page [11](11-advanced-rag-patterns.md) |

## The whole idea on one page: the RAG pipeline

A **RAG pipeline** is the fixed sequence of steps that turns **your data** plus **a question** into
an **answer grounded in that data**. "Pipeline" means each step's output feeds the next one, like
an assembly line. It has two halves:

![The RAG pipeline with real data: prepare once (load 13 files, 173 chunks, embed, store in Chroma), then answer each question (search, top 5, prompt, LLM)](../../assets/images/01-rag/rag-pipeline-example.svg)

**Part 1 · Prepare** (also called *ingestion*), once, before any question:

| Step | What happens | In module 01 |
|---|---|---|
| 1. Load | Read the documents | 13 `.py` files, 30,503 characters |
| 2. Chunk | Cut them into small pieces | 173 chunks of ≤ 256 characters |
| 3. Embed | Turn each chunk into numbers that capture its meaning | MiniLM: 384 numbers per chunk |
| 4. Store | Save vectors + text + file names, ready to search | Chroma vector DB |

**Part 2 · Answer**, on every question:

| Step | What happens | In module 01 |
|---|---|---|
| 5. Question | The user asks | "What is the task limit for a free user?" |
| 6. Search | Embed the question with the same model; find the nearest chunks | Compare with all 173 chunk vectors |
| 7. Top k | Keep only the best few | k = 5 |
| 8. Prompt | System prompt + question + those chunks | One message to the LLM |
| 9. LLM | Writes the answer from the chunks | gpt-4o-mini → "10 tasks (`TASK_LIMITS` in `billing.py`)" |

**R**etrieval = steps 5–7 (find the right pieces) → **A**ugmented = step 8 (add them to the
prompt) → **G**eneration = step 9 (the LLM answers).

> 📖 **Analogy: an open-book exam.** *Prepare* = putting sticky notes in your textbook before the
> exam. *Answer* = reading the question, flipping to the right notes, and writing the answer from
> them. Without RAG it's a closed-book exam: the LLM answers from memory, and may guess.

> 📏 **And eval?** Evaluation is **not** a step in this pipeline. It sits *outside* and checks it:
> golden questions go in, the chunks and answers that come out are compared with the known right
> ones. It runs when you change something, not on every question.
> → [Where does eval fit?](12-why-evaluation-metrics.md#where-does-eval-fit-outside-the-pipeline)

Every "kind of RAG" in this path is the **same pipeline with one or two steps swapped**: AST
changes step 2, BM25 changes steps 3–4 and 6, hybrid runs two searches in step 6, Graph RAG
replaces steps 2–4 and 6, and advanced patterns add extra steps. The code for all of them, side by
side: [modules/README](../../../modules/README.md).

## Where this appears in the code

For all four modules side by side, step by step, see [modules/README](../../../modules/README.md).

| Concept | File | Function |
|---|---|---|
| Load documents | [1_semantic_rag.py](../../../modules/01-rag/1_semantic_rag.py) | `load_codebase()` |
| Chunking | same | `chunk_code()` |
| Embeddings + vector DB | same | `build_vector_store()` |
| Retrieval with top-k | same | `build_agent()` → `as_retriever(search_kwargs={"k": k})` |
| Testing | [2_eval_rag.py](../../../modules/01-rag/2_eval_rag.py) | `run_test()` |
| AST chunking | [1_semantic_rag_ast.py](../../../modules/02-semanticrag-with-ast/1_semantic_rag_ast.py) | `chunk_code()` |
| BM25 search | [2_lexicalrag.py](../../../modules/03-lexicalrag/2_lexicalrag.py) | `tokenize()`, `BM25Retriever` |
| Hybrid merge (RRF) | [1_hybrid_rag.py](../../../modules/04-hybridrag/1_hybrid_rag.py) | `build_hybrid_retriever()` |

## Self-check before moving on

After all fifteen pages, you should be able to answer these without looking.
Each page has its own questions at the bottom, with answers.

- [ ] Why can't the LLM just answer questions about my private documents?
- [ ] Why do we cut documents into chunks instead of embedding the whole file?
- [ ] What is an embedding, in one sentence?
- [ ] What happens when chunks are small **and** k is small?
- [ ] Give two situations where RAG is the **wrong** tool.
- [ ] Why can a good-looking answer still hide bad retrieval?
- [ ] What is an AST, and why does it chunk code better than a character count?
- [ ] What are BM25's three scoring ideas?
- [ ] When is lexical search better than semantic search?
- [ ] What is Hybrid RAG, and why merge by rank (RRF) instead of by score?
- [ ] Users say answers are wrong: what do you check first?
- [ ] What is a golden dataset, and why can't you compute Recall@K without one?
- [ ] What's the difference between precision and recall? Between MRR and NDCG?
- [ ] What does faithfulness catch that retrieval metrics can't?

Words you don't know → [glossary](../../glossary.md).
