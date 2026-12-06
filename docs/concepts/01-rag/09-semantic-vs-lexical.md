# 9. Semantic vs. lexical search

> ⏱ 15 min · Prerequisites: [Embeddings](03-embeddings.md), [Lexical search and BM25](08-lexical-search-and-bm25.md) · [← Lexical search and BM25](08-lexical-search-and-bm25.md) · [Learning path](README.md) · [Next: Hybrid RAG →](10-hybrid-rag.md)

## In one sentence

**Semantic search finds chunks with the same _meaning_; lexical search finds chunks with the
same _words_. Each one wins different questions.**

## Why does it matter which one you use?

Each search fails on questions the other one handles well. These examples come from our own
modules:

![Semantic search matches meaning but misses exact names; lexical BM25 matches exact words but misses synonyms; neither always wins, so use both](../../assets/images/01-rag/semantic-vs-lexical.svg)

| | Semantic (embeddings) | Lexical (BM25) |
|---|---|---|
| Also called | **Dense** retrieval: every number in the vector is used | **Sparse** retrieval: each chunk uses only a few of all possible words |
| Matches | Meaning | Exact words |
| Needs | An embedding model + vector DB | A tokenizer + BM25 index |
| Strong at | Synonyms, everyday wording, other languages | Class/function names, APIs, error messages, IDs |
| Weak at | Exact names, IDs, codes | Synonyms, other wordings |
| Our proof | "generate bill" ≈ "create invoice" | `AuthService` → `class AuthService` #1 |
| Our failure | k=1: `AuthService` → `AuthError` | "generate bill" → `send_invoice` scores 0 |

## When to use which

| The question contains… | Example (our code) | Better search | Why |
|---|---|---|---|
| An exact class / function name | "What does `AuthService` do?" | **Lexical** | The exact word is in the code |
| An error message | "Invalid or expired session token" | **Lexical** | Exact text, word for word |
| An ID or code | "invoice INV-2024-0042" | **Lexical** | Meaning doesn't help with IDs |
| Everyday words for an idea | "How does the app stop users from creating too many tasks?" (T4b) | **Semantic** | The code says "limit", not "stop" |
| Synonyms | "generate bill" vs. code that says "create invoice" | **Semantic** | No shared word, same meaning |
| Another language | A question in Hindi about English docs | **Semantic** | Embeddings can match across languages |
| A mix: name + plain words | "Why does `check_task_limit` block free users?" | **Both** | Needs the exact name *and* the idea |

```
 Quick rule:
   Can you point to the exact word that will be in the answer?   → lexical
   Are you describing an idea in your own words?                 → semantic
   Not sure, or both?                                            → use both (next page)
```

## A small example: same 4 chunks, three searches

Four simplified chunks from our `sample_project`, and one question for each kind of search:

```
 C1:  class AuthError: "Raised when authentication or authorisation fails"
 C2:  class AuthService: login(), logout(), get_current_user()
 C3:  def check_task_limit(user): if current_count >= limit: raise BillingError
 C4:  TASK_LIMITS = { FREE: 10, PRO: 200, ENTERPRISE: 10_000 }
```

![Four chunks and three questions: semantic finds login for "sign in", BM25 finds AuthService by its exact name, hybrid merges both lists and puts TASK_LIMITS and check_task_limit on top](../../assets/images/01-rag/three-searches-example.svg)

### 1. Semantic: "How do I sign in?"

```
 "How do I sign in?" ──► embed ──► nearest vectors
    1. C2 AuthService: login()   ← "sign in" ≈ "login": same MEANING  ✅
    2. C1 AuthError              ← also about authentication
```

The words "sign in" never appear in the code; the **meaning** matches `login()`.

### 2. Lexical (BM25): "What does AuthService do?"

```
 "What does AuthService do?" ──► tokenize, drop stop words ──► ["authservice"]
    1. C2 AuthService   ← the exact word matches (score 0.91)  ✅
       C1, C3, C4       ← score 0: no shared word
```

And the reverse: ask BM25 *"How do I sign in?"* and it searches for `["sign"]`. The code says
"login", so **every chunk scores 0** ❌.

### 3. Hybrid (RRF): "Why can't free users create more tasks?"

This question mixes everyday words with one exact code word (`FREE`):

```
 Semantic list (meaning)              BM25 list (exact words)
 1. C3 check_task_limit  ("limit")    1. C4 TASK_LIMITS  ("free" matches FREE)
 2. C4 TASK_LIMITS                    (nothing else scores)
 3. C1 AuthError
```

> 🔎 Why doesn't BM25 find C3? The question says **"users"** and **"tasks"**; C3 says **"user"**
> and **"task"**. To BM25, a plural is a *different word* (our tokenizer doesn't reduce words to
> their root). Another small lexical gap.

Merging with RRF, where each list gives `1 / (60 + rank)` points:

| Chunk | Semantic | BM25 | Total | Final |
|---|---|---|---|---|
| C4 | rank 2 → 1/62 = 0.0161 | rank 1 → 1/61 = 0.0164 | **0.0325** | **#1** |
| C3 | rank 1 → 1/61 = 0.0164 | not found → 0 | **0.0164** | **#2** |
| C1 | rank 3 → 1/63 = 0.0159 | not found → 0 | 0.0159 | #3 |

The LLM gets **the number (C4) and the rule (C3)**: *"Free users can create up to 10 tasks;
`check_task_limit` raises `BillingError` when they reach it."*

### All three side by side

| Question | Semantic | Lexical (BM25) | Hybrid |
|---|---|---|---|
| "How do I sign in?" (different words) | ✅ finds `login()` | ❌ score 0 everywhere | ✅ semantic finds it |
| "What does AuthService do?" (exact name) | ⚠️ may return `AuthError` ([real k=1 run](04-chunk-size-and-k.md#real-example-k--1-vs-k--4)) | ✅ exact match | ✅ BM25 finds it |
| "Why can't free users create more tasks?" (mixed) | ✅ finds the rule (C3) | ⚠️ finds only the number (C4) | ✅ both on top |

> 📏 The BM25 results above were computed with module 03's real tokenizer and `rank_bm25` on these
> 4 chunks. The semantic ranks are illustrative: run the questions through modules 01, 03 and 04
> to see the real ones after `🔍 search_codebase(...)`.

## "Is it better to use just one of them?"

Usually **no**. Real users mix exact names and everyday words, and you can't know in advance
which kind of question comes next. That's why most systems use both: that's
[Hybrid RAG](10-hybrid-rag.md).

Just one can be fine when your questions are always of one kind: for example, only exact
error-code lookups (lexical), or only "find similar support tickets" (semantic).

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "Semantic search is newer, so it's always better" | It loses on exact names, IDs and error messages (the `AuthService` example). |
| "Lexical search is outdated" | It's still the default in Elasticsearch, OpenSearch and Solr, and it's very hard to beat on exact text. |
| "If semantic search misses, raise k" | Sometimes that helps (k=1 → k=4 fixed `AuthService`), but for exact names lexical search is the real fix. |

## Check yourself

<details>
<summary>1. A user searches for "ERR_TOKEN_EXPIRED". Semantic or lexical?</summary>

Lexical. It's an exact code: the answer contains exactly that text, and embeddings are weak at IDs.
</details>

<details>
<summary>2. "Which code stops people who don't pay from adding more work items?" Semantic or lexical?</summary>

Semantic. None of these words ("pay", "work items") appear in the code; the code says
"plan", "tasks" and "limit". Only meaning connects them.
</details>

<details>
<summary>3. Why do most real systems use both?</summary>

Users ask both kinds of questions, often mixed in one sentence, and you can't know in advance which
kind is coming. Using both covers each one's blind spot.
</details>

---

[← Lexical search and BM25](08-lexical-search-and-bm25.md) · [Back to learning path](README.md) · [Next: Hybrid RAG →](10-hybrid-rag.md)
