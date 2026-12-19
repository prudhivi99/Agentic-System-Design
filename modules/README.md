# Modules: one pipeline, five kinds of RAG

> Read this **after** running at least module 01. It shows, in code, which step each module
> changes. Theory for each step: [RAG learning path](../docs/concepts/01-rag/README.md).

## In one sentence

**All five modules run the same steps: load, chunk, index, search, LLM. Each one changes only
some of them.**

![A grid of modules 01 to 05 against the pipeline steps: 02 changes chunking to AST, 03 changes index and search to BM25, 04 runs both and merges them, 05 builds a graph and walks it](../docs/assets/images/01-rag/modules-compared.svg)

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

### 05 · Graph RAG: changes steps 2, 3–4 and 6

```python
files = load_codebase(repo_path)                                  # same files, but WHOLE (no chunking)
relationships = extract_relationships(build_extractor(llm), files)  # ← CHANGED: LLM extracts facts (1 call per file)
graph = build_graph(relationships)                                  # ← CHANGED: facts → graph (NetworkX or Neo4j)
names, context = graph_retrieve(graph, entity_extractor, question)  # ← CHANGED search: names → walk N hops
```

Inside the changed steps:

```
 index:  each file → LLM fills GraphDocument schema → (subject, predicate, object) facts → graph
 search: question → LLM extracts code names → match nodes → walk --depth hops → ≤150 facts → QnA agent
```

Finds by **connections**. → [Graph RAG learning path](../docs/concepts/03-graph-rag/README.md) · [module 05](05-graphrag/README.md)

## Summary

| Step | 01 Semantic | 02 + AST | 03 Lexical | 04 Hybrid | 05 Graph |
|---|---|---|---|---|---|
| 1. Load | `.py` files | same | same | same | same (whole files) |
| 2. Chunk | ~256 chars (173) | **whole classes / functions (28)** | ~256 chars (173) | ~256 chars (173) | **none** |
| 3–4. Index | MiniLM → Chroma | MiniLM → Chroma | **words → BM25** | **both** | **LLM facts → graph** |
| 6. Search by | meaning | meaning | **exact words** | **both, merged (RRF)** | **connections (hops)** |
| 7. Top k | 5 | 1 (your k=1 experiment) | 4 | **up to 8** (4 + 4) | **≤ 150 facts** |
| 8–9. LLM | gpt-4o-mini agent | same | same | same + call limits | QnA agent (no tools) |
| Function that changes | (base) | `chunk_code()` | `build_bm25_retriever()` | `build_hybrid_retriever()` | `extract_relationships()`, `build_graph()`, `graph_retrieve()` |

```
 AST     changes HOW the code is CUT       (step 2, prepare time)
 BM25    changes HOW the pieces are FOUND  (steps 3–4 + 6)
 Hybrid  finds them BOTH ways and merges   (steps 3–4 + 6)
 Graph   stores CONNECTIONS and walks them (steps 2, 3–4 + 6)
```

## Beyond RAG: module 06 (memory)

Modules 01–05 change how the **right code is found** (gap 1 on the [big map](../docs/concepts/00-ai-basics/02-the-big-map.md)).
Module 06 is about a different gap: the LLM **forgets** everything between calls. It has no
load, chunk or index steps, so it isn't in the grid above. It compares two tiny chat loops:

| | `1_stateless.py` | `2_stm_ram.py` |
|---|---|---|
| Sent on each call | System prompt + the new message | System prompt + the whole chat so far |
| "What's my name?" after telling it | ❌ can't know | ✅ remembers (until you restart) |

→ [Module 06](06-memory/README.md) · [Short-term memory](../docs/concepts/04-context-engineering/02-short-term-memory.md)

## Ideas for the next RAG module

Because each module changes one step, you can **combine** them:
- AST chunks + hybrid search: better pieces *and* both kinds of search.
- An agent with three tools (semantic, keyword, graph) that picks one per question:
  see [Agentic RAG](../docs/concepts/02-agentic-ai/03-agentic-rag.md).
- Add a reranker after the search (step 6½): see [Advanced RAG patterns](../docs/concepts/01-rag/11-advanced-rag-patterns.md).
- Print Hit@K, Recall@K and MRR for every module on the same test cases, to compare them with
  numbers: see [Retrieval metrics](../docs/concepts/01-rag/14-retrieval-metrics.md).
