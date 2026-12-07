# 12. Evaluation metrics: why and what

> ⏱ 15 min · Prerequisites: [Testing a RAG system](06-evaluating-rag.md) · [← Advanced RAG patterns](11-advanced-rag-patterns.md) · [Learning path](README.md) · [Next: The golden dataset →](13-golden-dataset.md)

## In one sentence

**Metrics turn "it looks better" into numbers, and measuring each part separately tells you
_which_ part to fix.**

## Why do we need metrics?

A question passes through several parts before an answer comes out:

```
 Question → Retriever → Chunks → LLM → Answer
```

Now you change something: the embedding model, the chunk size, the overlap, `k`, the
retriever, a reranker, the prompt, or the LLM itself. **Did the system get better?**

![Without metrics a change only looks or feels better; with metrics you can see the scores go up](../../assets/images/01-rag/eval-why-metrics.svg)

| Without metrics | With metrics |
|---|---|
| "Looks better" | Recall@5: 0.62 → 0.80 |
| "Feels better" | Faithfulness: 0.85 → 0.91 |
| "Maybe better?" | Correctness: 0.70 → 0.78 |
| Two people disagree, nobody can prove it | Everyone sees the same numbers |

> 💡 You already did this by hand in module 01: tick the facts, count file hits and chunk
> hits. Metrics are the same idea, made automatic and comparable.

## Where does eval fit? Outside the pipeline

**Eval** (short for *evaluation*) is **not a step inside** the RAG pipeline. The pipeline
*answers* questions; eval *checks* the pipeline from the outside, like an exam with an answer key:

![Eval sits outside the RAG pipeline: golden questions go in, chunks and answers come out, and eval compares them with the known right answers](../../assets/images/01-rag/eval-outside-pipeline.svg)

1. Take the questions from your **golden dataset** (e.g. T1–T10).
2. Run each one through the **normal pipeline** (steps 5–9).
3. Compare the **chunks** it retrieved and the **answer** it wrote with the known right ones.
4. Turn that comparison into **scores**: Recall@K, MRR, faithfulness…

Each part of the pipeline has a metric that checks it:

| Pipeline step ([the RAG pipeline](README.md#the-whole-idea-on-one-page-the-rag-pipeline)) | What can go wrong | Metric that catches it |
|---|---|---|
| 2. Chunk | The answer is cut in half | Recall@K |
| 3–6. Embed, store, search | The wrong chunks are found | Recall@K, Hit rate, MRR |
| 7. Top k / reranking | Good chunks too far down, or too much noise | Precision@K, NDCG |
| 9. LLM | Invents facts, or answers the wrong question | Faithfulness, answer relevancy |
| The whole pipeline | The final answer is wrong | Factual correctness |

### When does eval run?

![Eval runs at three moments: offline while building, before release as a gate, and in production on samples](../../assets/images/01-rag/eval-when.svg)

| Moment | How | Why |
|---|---|---|
| **1. While building** (offline) ⭐ | Run the golden dataset after **every** change: chunk size, `k`, model, prompt | To know if the change helped. This is what you did with T1–T10. |
| **2. Before release** | The golden dataset is a **gate**: scores must not drop | Catch regressions, like unit tests in CI |
| **3. In production** (online) | Check samples of real answers (LLM judge, users' thumbs up/down) | Find new failures, and add them to the golden dataset |

So eval does **not** run when a user asks a question. It runs when **you** change something (and
on samples in production).

### Eval vs. a check step inside the pipeline

Some advanced patterns add a check **inside** the pipeline, such as
[Corrective RAG or a fact-check step](11-advanced-rag-patterns.md#step-6--check-the-answer). Don't
mix them up:

| | Eval | Check step (Corrective / Self-RAG / fact-check) |
|---|---|---|
| Where | **Outside** the pipeline | **Inside** the pipeline, an extra step |
| When | When you change something (and on samples) | On **every** user question |
| Purpose | Measure quality, catch regressions | Fix *this* answer before the user sees it |
| Needs known right answers? | Yes: the golden dataset | No |

## Measure each part, so you know where it broke

A bad answer can come from **anywhere**:
- the retriever missed the right chunk
- the chunks were too small
- a reranker pushed the best chunk down
- the LLM made something up

If you only look at the final answer, you can only guess which. So we measure at **three levels**:

![Three levels of RAG evaluation: retrieval metrics, generation metrics, end-to-end metrics](../../assets/images/01-rag/eval-three-levels.svg)

| Level | Question it answers | Example metrics | Page |
|---|---|---|---|
| 1. Retrieval | Did we retrieve the right chunks? | Recall@K, Precision@K, Hit rate, MRR, NDCG | [14](14-retrieval-metrics.md) |
| 2. Generation | Did the LLM write a good answer from them? | Faithfulness, Answer relevancy | [15](15-generation-metrics.md) |
| 3. End-to-end | Did the user get the correct result? | Factual correctness | [15](15-generation-metrics.md) |

## A low score points to a layer

![Four layers and their metrics: chunking, retrieval, reranking, generation, plus end-to-end correctness](../../assets/images/01-rag/eval-stack.svg)

| If this is low… | …look at this first |
|---|---|
| Recall@K | Retrieval or chunking: the right chunks aren't coming back |
| Precision@K | Too much noise: `k` too big, chunks too big, or no reranker |
| MRR / NDCG | Ranking: the right chunks come back, but too far down |
| Faithfulness | Generation: the LLM adds things that aren't in the chunks |
| Answer relevancy | Generation: the LLM answers a different question |
| Correctness, but all the above are fine | The golden answer itself, or a question type you never tested |

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "I'll just read a few answers" | Fine for a first look, but you can't compare 10 versions by eye, and you'll miss regressions. |
| "One overall score is enough" | It tells you *that* something broke, not *where*. Measure each layer. |
| "Metrics first, test questions later" | Metrics need known right answers to compare against. That's the [golden dataset](13-golden-dataset.md), next page. |

## Check yourself

<details>
<summary>1. You switched the embedding model. The answers "feel" better. What's missing?</summary>

Numbers. Run the same test questions before and after and compare metrics such as Recall@K and
faithfulness; otherwise it's just an opinion.
</details>

<details>
<summary>2. Recall@5 is high, but faithfulness is low. Which part do you fix?</summary>

Generation. The right chunks are being retrieved, but the LLM adds things that aren't in them:
improve the prompt or add a fact-check step.
</details>

<details>
<summary>2b. Does eval run every time a user asks a question?</summary>

No. Eval sits outside the pipeline and runs when you change something (and on samples in
production). A check step like Corrective RAG is what runs on every question.
</details>

<details>
<summary>3. Name the three levels of RAG evaluation.</summary>

Retrieval (right chunks?), generation (good answer from the chunks?), end-to-end (correct result
for the user?).
</details>

---

[← Advanced RAG patterns](11-advanced-rag-patterns.md) · [Back to learning path](README.md) · [Next: The golden dataset →](13-golden-dataset.md)
