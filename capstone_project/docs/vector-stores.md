# Vector stores: ChromaDB vs. Qdrant, semantic vs. hybrid

> 12 min read · Prerequisites: [embeddings](../../docs/concepts/01-rag/03-embeddings.md), [BM25](../../docs/concepts/01-rag/08-lexical-search-and-bm25.md), [hybrid RAG and RRF](../../docs/concepts/01-rag/10-hybrid-rag.md) · [← Architecture](architecture.md) · [Roadmap →](roadmap.md)

## In one sentence

**my_claude can keep its chunks in ChromaDB (a library inside Python, meaning-only search) or
in Qdrant (a database server), and Qdrant can also store word vectors, so it can do hybrid
search (meaning + exact words) in a single collection.**

## Why do we need a second vector store?

Phase 3 of the [roadmap](roadmap.md) is **hybrid search**: find code by its meaning *and* by
its exact words. Look at two questions about `sample_project`:

| Question | What finds it best | Why |
|---|---|---|
| "How does billing check what plan a user is on?" | **meaning** (dense) | The question doesn't use the code's exact words |
| "Where is `AuthError` raised?" | **exact words** (BM25) | `AuthError` is a name; an embedding blurs it with other "error" classes |

ChromaDB can only search by meaning. The first plan was to add **Elasticsearch** for BM25 and
merge the two result lists ourselves with RRF, like module 04. That means two databases, two
indexers, and merge code to write.

**Qdrant can store both kinds of vectors in one collection and merge them itself**, so hybrid
search needs one database and one indexer:

| | Plan A: ChromaDB + Elasticsearch | Plan B: Qdrant hybrid (built) |
|---|---|---|
| Databases to run | 2 | 1 |
| Indexers to write | 2 (one per database) | 1 (`hybrid_qdrant.py`) |
| Who merges the results | our code (RRF, as in module 04) | Qdrant (RRF built in) |
| Can the two copies get out of sync? | yes: one indexer can fail | no: one point holds both vectors |

---

## Part 1 · ChromaDB vs. Qdrant

![ChromaDB vs Qdrant in 7 rows: where it runs, where data lives, collection name, searches, setup, our files, when to pick it](../../docs/assets/images/capstone/capstone-chroma-vs-qdrant.svg)

Both do the same core job: **store chunks + vectors, and return the nearest ones**. The big
difference is *where they run*:

- **ChromaDB is a library.** It runs **inside** my_claude's Python process and saves to a
  `.chromadb/` folder in the project you run from. Nothing to install, nothing to log in to.
- **Qdrant is a server.** my_claude talks to it over the network, at `QDRANT_URL`. It can be
  Qdrant Cloud (free tier) or Docker on your laptop. One server holds many **collections**
  (one per project + mode).

```
 ChromaDB                                Qdrant
 ┌───────────── your laptop ──────┐      ┌─── your laptop ───┐       ┌──── Qdrant server ────┐
 │ my_claude ──► .chromadb/       │      │ my_claude ────────┼─HTTP─►│ codebase_api_1a2b3c_… │
 │ (same Python process)          │      │                   │       │ codebase_web_9f8e7d_… │
 └────────────────────────────────┘      └───────────────────┘       └───────────────────────┘
```

### Collection names: why Qdrant's are so long

With ChromaDB, every project has its **own** `.chromadb/` folder, so the collection can always
be called `codebase`. With Qdrant, all projects share **one** server, so the name itself has to
keep them apart. `context/qdrant_collection.py` builds it:

```
 codebase _ sample_project _ bd9a17 _ hybrid
 ───┬────   ──────┬───────   ──┬───   ──┬───
 prefix     folder name      hash of  semantic or hybrid
 (config)   you run from     the full
                             path
```

- **Folder name**: so project A never answers questions about project B.
- **Hash of the full path**: so `~/work/api` and `~/personal/api` don't share a collection.
- **Mode**: a hybrid search on a semantic-only collection would crash (no BM25 vectors in it).

`bd9a17` is the real hash from our test run; yours will differ, because your path differs.

### When to use which

| Use ChromaDB when… | Use Qdrant when… |
|---|---|
| You're learning, or working offline | You want hybrid search (phase 3) |
| One person, one laptop | Several machines or people share one index |
| You don't want any setup | You're fine adding `QDRANT_URL` + `QDRANT_API_KEY` |
| The repo is small | The index is big (a server can scale; a folder can't) |

---

## Part 2 · Semantic Qdrant vs. hybrid Qdrant

![Qdrant semantic vs hybrid: what is stored per chunk, and how a question is searched](../../docs/assets/images/capstone/capstone-semantic-vs-hybrid.svg)

### A · What is stored

Qdrant calls one stored item a **point**. In our code, one point = one chunk.

- **`semantic_qdrant.py`** stores the text, the metadata (file, name, type, lines) and **one
  dense vector**: 1,536 numbers from OpenAI `text-embedding-3-small`. Every number is used, and
  together they capture the chunk's *meaning*.
- **`hybrid_qdrant.py`** stores all of that **plus a sparse vector**: a short list of only the
  words that appear in the chunk, each with a weight. Every other word in the language is
  zero, so only the non-zero ones are stored. That's what *sparse* means.

```
 dense  (meaning):  [0.012, -0.031, 0.044, 0.007, … 1,536 numbers, all used]
 sparse (words):    { billing: 4, plan: 3, limit: 2 }      ← only words in the chunk
                    (the real model stores word IDs, not words; numbers are an illustration)
```

The sparse vector comes from the **`Qdrant/bm25`** model (via `FastEmbedSparse`). It's not a
neural network: it splits text into words, drops stop words like "the", and counts. That's the
**TF** half of [BM25](../../docs/concepts/01-rag/08-lexical-search-and-bm25.md). The **IDF**
half (rare words count more) needs statistics from the *whole* collection, so Qdrant adds it at
search time. It only does that when the collection was created with `modifier: IDF` (see the
fix below).

### B · How a question is searched

- **Semantic:** embed the question, find the 5 nearest chunks by cosine similarity. One search.
- **Hybrid:** Qdrant runs **two searches** in one request (a *prefetch*): the top 5 by meaning
  and the top 5 by BM25. Then it merges the two lists with **RRF** and returns the top 5.

RRF here is the same idea as in [module 04](../../docs/concepts/01-rag/10-hybrid-rag.md#reciprocal-rank-fusion-rrf):
each list gives a chunk points for its **rank**, not its raw score, and the points are added up.
Two details differ from our module 04 code, checked in `qdrant-client`'s source:

| | Module 04 (`EnsembleRetriever`) | Qdrant hybrid |
|---|---|---|
| Points per list | `weight / (60 + rank)` | `1 / (2 + rank)`, rank starting at 0 |
| Weights per retriever | yes (e.g. 0.3 BM25, 0.7 semantic) | no: both lists count the same |
| Where it runs | our Python process | inside Qdrant |
| How many results | every unique chunk from both lists | the top k (5) |

### `retrieval_mode`: three searches from one hybrid collection

`hybrid_qdrant.py` **always stores both** vectors. `retrieval_mode` in `config.yaml` only picks
which ones to *search*, so you can switch without re-indexing:

| `retrieval_mode` | Searches | Good for |
|---|---|---|
| `dense` | meaning only (same as semantic) | questions in plain English |
| `sparse` | BM25 words only | exact names: `AuthError`, `check_task_limit` |
| `hybrid` (default) | both, merged with RRF | a mix of both; the safe default |

### With vs. without hybrid, in our test

We ran all five setups on `sample_project`, with **stand-ins** for the two models (no OpenAI
key or internet here): a word-hashing embedder for dense, a word-counting stand-in for
`Qdrant/bm25`, and an in-memory Qdrant. So the *plumbing* is real (our indexers, retrievers, the
tool, Qdrant's RRF), but the exact rankings will differ with the real models.

| Query | Dense only | Sparse only | Hybrid |
|---|---|---|---|
| `check_task_limit billing plan limit` | `TaskService` ranked **5th** | `TaskService` **1st** | `TaskService` **2nd**, after `BillingService` |
| `AuthError` | 5 results, `AuthError` 1st | only **3** results | 5 results, `AuthError` 1st, `AuthService` 2nd |

What this shows:

1. **BM25 lifts exact matches.** `TaskService` contains `check_task_limit`; dense search put it
   5th, BM25 put it 1st, and hybrid kept it near the top.
2. **Sparse search can return fewer than k.** BM25 only returns chunks that contain at least one
   query word: only 3 chunks mention "AuthError". Dense search always returns k, even if they're
   poor matches.
3. **Hybrid gets the best of both** without you choosing per question.

---

## Part 3 · How my_claude picks one: `config.yaml`

![config.yaml picks the store: factory.py returns semantic_chroma, semantic_qdrant or hybrid_qdrant](../../docs/assets/images/capstone/capstone-store-switch.svg)

Two **factories** read `config.yaml` and return the matching function:

- `context/indexers/factory.py`: `get_indexer()` (build the index) and `get_index_inspector()`
  (for `/show_semantic_index`)
- `context/retrievers/factory.py`: `get_retriever()` (used by the `search_codebase` tool)

| `vector_store.provider` | `rag.mode` | Files used | Search |
|---|---|---|---|
| `chroma` | any | `semantic_chroma.py` | dense (hybrid logs a warning and falls back) |
| `qdrant` | `semantic` | `semantic_qdrant.py` | dense |
| `qdrant` | `hybrid` (**default**) | `hybrid_qdrant.py` | `retrieval_mode`: dense, sparse or hybrid |

The agent, the tool and `main.py` don't know which store is used. That's the point of a
factory: add a store by adding files and one `elif`, without touching the agent.

### Fixed in this version

| Problem | Effect | Fix |
|---|---|---|
| `main.py` and `agent/tools.py` still imported `semantic_chroma` directly | The factories were never called: `provider: qdrant` changed nothing, and every question still went to ChromaDB | `main.py` uses `get_indexer()` / `get_index_inspector()`; the tool uses `get_retriever()` |
| The hybrid collection was created without the IDF modifier | `Qdrant/bm25` only counts words; without IDF, common words (`self`, `return`) weigh as much as rare names (`AuthError`) | `sparse_vector_params={"modifier": models.Modifier.IDF}` in `hybrid_qdrant.py` |
| `.env.example` had no Qdrant keys | Setup didn't say what to fill in | Added `QDRANT_URL` and `QDRANT_API_KEY` |
| `config.yaml` said the Chroma collection name gets a `_<folder>_<hash>_<mode>` suffix | Wrong: only Qdrant names do | Comment corrected |

The Chroma "skip if the index already has chunks" check also moved from `main.py` into
`semantic_chroma.py`, so all three indexers behave the same way.

## Common beginner mistakes

| Mistake | What happens | Instead |
|---|---|---|
| Leaving `QDRANT_URL` empty with `provider: qdrant` | The client tries `localhost:6333` and start-up fails with a connection error | Fill in `.env`, or set `provider: chroma` |
| Thinking "hybrid" means "the LLM picks a search" | Confusing hybrid with agentic | Hybrid = **always** both searches, merged. Agentic = the LLM decides ([page 10](../../docs/concepts/01-rag/10-hybrid-rag.md#hybrid-vs-agentic-who-decides)) |
| Switching `rag.mode` and expecting the old index to be reused | Semantic and hybrid are **different collections**: the first run in the new mode re-indexes | Expected: indexing runs once per mode |
| Comparing scores across modes | The `distance` field is a cosine distance in Chroma (lower = better), a similarity in Qdrant dense (higher = better) and an RRF score in hybrid | Only compare ranks within one mode ([known issue 12](roadmap.md#known-issues-from-the-code-review)) |
| Using a different embedder to search than to index | Vectors from two models can't be compared: results are random | One `get_embedder()` for both paths (already the case) |

## Check yourself

<details>
<summary>1. Why does a Qdrant collection name include the folder name and a hash, but the Chroma one doesn't?</summary>

Chroma saves into a `.chromadb/` folder *inside* each project, so the folder already keeps
projects apart. Qdrant is one shared server, so the name has to: the folder name for
readability, the path hash for two folders with the same name.
</details>

<details>
<summary>2. What is the difference between a dense and a sparse vector?</summary>

Dense: a fixed list of numbers (1,536 here), all used, capturing meaning. Sparse: only the words
that appear in the chunk, each with a weight; everything else is zero and isn't stored.
</details>

<details>
<summary>3. You set <code>retrieval_mode: sparse</code> and ask "how are users kept from doing too much?". Why might the results be poor?</summary>

Sparse is BM25: it only matches the question's exact words. The code says `limit`, `plan` and
`check_task_limit`, not "kept from doing too much", so few or no chunks match. Dense or hybrid
would find it by meaning.
</details>

<details>
<summary>4. Why must the hybrid collection be created with the IDF modifier?</summary>

The `Qdrant/bm25` model only counts words in each chunk (TF). IDF needs to know how rare a word
is across the whole collection, which only Qdrant knows, and it adds it at search time only if
the collection has `modifier: IDF`. Without it, `self` and `return` count as much as `AuthError`.
</details>

<details>
<summary>5. With <code>provider: chroma</code> and <code>mode: hybrid</code>, what search runs?</summary>

Semantic (dense) Chroma. Chroma has no BM25, so the factory falls back and logs a warning.
</details>

---

> [← Architecture](architecture.md) · [Capstone home](../README.md) · [Roadmap →](roadmap.md)
