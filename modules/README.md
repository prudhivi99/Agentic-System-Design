# Modules: one pipeline, four kinds of RAG

> Read this **after** running at least module 01. It shows, in code, which step each module
> changes. Theory for each step: [RAG learning path](../docs/concepts/01-rag/README.md).

## In one sentence

**All four modules run the same steps: load, chunk, index, search, LLM. Each one changes only
one or two of them.**

![A grid of modules 01 to 04 against the pipeline steps: module 02 changes chunking to AST, module 03 changes index and search to BM25, module 04 runs both searches and merges them](../docs/assets/images/01-rag/modules-compared.svg)

## The base pipeline (module 01)

Every module's `main` follows the same four lines:

```python
docs   = load_codebase(repo_path)           # step 1:    LOAD   the .py files
chunks = chunk_code(docs)                   # step 2:    CHUNK  cut them into pieces
vector_store = build_vector_store(chunks)   # steps 3–4: INDEX  embed each chunk + store it
agent  = build_agent(vector_store)          # steps 6–9: SEARCH + LLM (when you ask a question)
```

The first three lines run **once, at startup** (prepare). The agent runs **on every question**
(answer):

```
 ══ PREPARE (once, at startup) ══════════════════════════════════════
  1. Load  →  2. Chunk  →  3. Embed  →  4. Store
                                           │  (sits ready)
 ══ ANSWER (every question) ═══════════════│═════════════════════════
  5. Question ──► 6. 🔍 SEARCH ◄───────────┘
                        │
                        ▼
                  7. Top k chunks ──► 8. Prompt = question + chunks ──► 9. LLM ──► answer
```

> 💡 You can see step 6 happen: every time the scripts print `🔍 search_codebase('…')`, the
> agent is running the search. Because the **LLM decides** when to search (and can search more
> than once), this is agentic RAG.

## Module by module

### 01 · Semantic RAG (the base)

```python
docs   = load_codebase(repo_path)
chunks = chunk_code(docs)                   # every ~256 characters, 32 overlap → 173 chunks
vector_store = build_vector_store(chunks)   # MiniLM embeddings → Chroma
agent  = build_agent(vector_store)          # search: nearest vectors, top k = 5
```

Inside the search step:

```
 question → embed it (same MiniLM) → Chroma finds the 5 closest chunk vectors → LLM
```

Finds by **meaning**. → [Embeddings](../docs/concepts/01-rag/03-embeddings.md) · [module 01](01-rag/README.md)

### 02 · Semantic RAG + AST chunking: changes step 2

```python
docs   = load_codebase(repo_path)                    # same
chunks = chunk_code(docs)                            # ← CHANGED: AST, whole classes / functions → 28 chunks
vector_store = build_vector_store(chunks)            # same: MiniLM → Chroma
agent  = build_agent(vector_store)                   # same search (k = 1 in the file right now)
```

Inside the changed step:

```
 billing.py → ast.parse() → tree → top-level class or function? → cut out its source → 1 chunk each
              (constants like TASK_LIMITS are skipped)
```

**Same search, better pieces.** → [Chunking code with AST](../docs/concepts/01-rag/07-chunking-code-with-ast.md) · [module 02](02-semanticrag-with-ast/README.md)

### 03 · Lexical RAG (BM25): changes steps 3–4 and 6

```python
docs   = load_codebase(repo_path)                    # same
chunks = chunk_code(docs)                            # same: ~256 characters → 173 chunks
retriever = build_bm25_retriever(chunks)             # ← CHANGED: words → BM25 index (no embeddings, no Chroma)
agent  = build_agent(retriever)                      # ← CHANGED search: keyword score, top k = 4
```

Inside the changed steps:

```
 index:  each chunk → tokenize() → list of words → BM25 index
 search: question → tokenize() → score every chunk by shared words (BM25) → top 4 → LLM
```

Finds by **exact words**. → [Lexical search and BM25](../docs/concepts/01-rag/08-lexical-search-and-bm25.md) · [module 03](03-lexicalrag/README.md)

### 04 · Hybrid RAG: changes steps 3–4 and 6

```python
docs   = load_codebase(repo_path)                         # same
chunks = chunk_code(docs)                                 # same: ~256 characters → 173 chunks
retriever = build_hybrid_retriever(chunks, args.weights)  # ← CHANGED: builds BOTH indexes
agent  = build_agent(retriever)                           # ← CHANGED search: both, then merge
```

Inside the changed steps:

```
 index:  chunks → MiniLM → Chroma        AND   chunks → tokenize → BM25
 search: question ─┬─► semantic top 4 ─┐
                   └─► BM25 top 4 ─────┴─► merge with weighted RRF ─► up to 8 chunks ─► LLM
```

Finds by **meaning and words**. → [Hybrid RAG](../docs/concepts/01-rag/10-hybrid-rag.md) · [module 04](04-hybridrag/README.md)

## Summary

| Step | 01 Semantic | 02 + AST | 03 Lexical | 04 Hybrid |
|---|---|---|---|---|
| 1. Load | `.py` files | same | same | same |
| 2. Chunk | ~256 chars (173) | **whole classes / functions (28)** | ~256 chars (173) | ~256 chars (173) |
| 3–4. Index | MiniLM → Chroma | MiniLM → Chroma | **words → BM25** | **both** |
| 6. Search by | meaning | meaning | **exact words** | **both, merged (RRF)** |
| 7. Top k | 5 | 1 (your k=1 experiment) | 4 | **up to 8** (4 + 4) |
| 8–9. LLM | gpt-4o-mini agent | same | same | same + call limits |
| Function that changes | (base) | `chunk_code()` | `build_bm25_retriever()` | `build_hybrid_retriever()` |

```
 AST     changes HOW the code is CUT     (step 2, prepare time)
 BM25    changes HOW the pieces are FOUND (steps 3–4 + 6)
 Hybrid  finds them BOTH ways and merges  (steps 3–4 + 6)
```

## Ideas for a module 05

Because each module changes one step, you can **combine** them:
- AST chunks + hybrid search: better pieces *and* both kinds of search.
- Add a reranker after the search (step 6½): see [Advanced RAG patterns](../docs/concepts/01-rag/11-advanced-rag-patterns.md).
- Print Hit@K, Recall@K and MRR for every module on the same test cases, to compare them with
  numbers: see [Retrieval metrics](../docs/concepts/01-rag/14-retrieval-metrics.md).
