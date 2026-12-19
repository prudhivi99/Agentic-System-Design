# Agentic System Design

My learning repo for a **Gen AI / Agentic System Design** course: concept notes with diagrams,
runnable exercises, and a final project.

> **Written for beginners, including future me.** Every concept page explains *why* before
> *how*, uses diagrams and real examples from our code, and ends with **"Check yourself"**
> questions (click to reveal the answer). If something doesn't click, run the code and come
> back; it gets clearer each time.

## 🧭 Start here

```mermaid
flowchart LR
    S["0. Setup<br/>(10 min)"] --> R["1. RAG concepts<br/>(15 short pages)"]
    R --> M1["Run module 01-rag<br/>+ experiments"]
    M1 --> A["2. Agentic AI concepts<br/>(5 short pages)"]
    A --> P["Final project"]
```

| Step | What | Link |
|---|---|---|
| 0 | Install tools and run your first script | [Environment setup](docs/setup/environment.md), [uv for beginners](docs/setup/uv.md) |
| 1 | Learn RAG: why, chunking, embeddings, chunk size and k, when (not) to use, testing | [RAG learning path](docs/concepts/01-rag/README.md) |
| 2 | Run the RAG agent and do the experiments | [Module 01 – RAG](modules/01-rag/README.md), [Module 02 – AST chunking](modules/02-semanticrag-with-ast/README.md), [Module 03 – Lexical RAG](modules/03-lexicalrag/README.md), [Module 04 – Hybrid RAG](modules/04-hybridrag/README.md) |
| 2b | Learn Graph RAG, then run its module | [Graph RAG learning path](docs/concepts/03-graph-rag/README.md), [Module 05 – Graph RAG](modules/05-graphrag/README.md) |
| 3 | Learn agents: the loop, building blocks (with the animated tool call), agentic RAG, use cases, MCP | [Agentic AI learning path](docs/concepts/02-agentic-ai/README.md) |
| 3b | Learn context engineering: the context window, short- and long-term memory | [Context engineering learning path](docs/concepts/04-context-engineering/README.md) |
| 3c | Learn LLMOps: tracing with LangSmith vs. Langfuse | [LLMOps learning path](docs/concepts/05-llmops/README.md) |
| 4 | Build the final project (and see more project ideas) | [Project](capstone_project/README.md), [Agent project ideas](docs/project-ideas.md) |

Stuck on a word? → [Glossary](docs/glossary.md)

📅 **Where am I in the course?** → [Course roadmap](docs/course-roadmap.md): all 5 sections, each
topic linked to its doc, with ✅ / 🟡 / ⚪ status. Currently: **week 1, section 1**.

## 📚 Concepts

### 01 – RAG (Retrieval-Augmented Generation)

| # | Page | Key question it answers |
|---|---|---|
| 1 | [Why RAG?](docs/concepts/01-rag/01-why-rag.md) | What problem does RAG solve? With vs. without RAG |
| 2 | [Chunking](docs/concepts/01-rag/02-chunking.md) | Why cut documents into pieces? How? |
| 3 | [Embeddings and vector search](docs/concepts/01-rag/03-embeddings.md) | How does "search by meaning" work? |
| 4 | [Chunk size and k](docs/concepts/01-rag/04-chunk-size-and-k.md) | What happens with small/big chunks and small/big k? How to choose? |
| 5 | [When to use RAG, and when not](docs/concepts/01-rag/05-when-to-use-rag.md) | RAG vs. SQL, APIs, grep, long context; use cases by industry |
| 6 | [Testing a RAG system](docs/concepts/01-rag/06-evaluating-rag.md) | How do I know a change made it better? |
| 7 | [Chunking code with AST](docs/concepts/01-rag/07-chunking-code-with-ast.md) | What is an AST? Why does it chunk code better? What does it miss? |
| 8 | [Lexical search and BM25](docs/concepts/01-rag/08-lexical-search-and-bm25.md) | How does keyword search work? Why does it find exact names? |
| 9 | [Semantic vs. lexical](docs/concepts/01-rag/09-semantic-vs-lexical.md) | Which search wins which questions? |
| 10 | [Hybrid RAG](docs/concepts/01-rag/10-hybrid-rag.md) | How do you combine several retrievers, and merge their results? |
| 11 | [Advanced RAG patterns](docs/concepts/01-rag/11-advanced-rag-patterns.md) | RAPTOR, HyDE, reranking, Corrective RAG, Self-RAG: what does each fix? |
| 12 | [Evaluation metrics: why and what](docs/concepts/01-rag/12-why-evaluation-metrics.md) | How do I know a change made it better, and which part broke? |
| 13 | [The golden dataset](docs/concepts/01-rag/13-golden-dataset.md) | What is the "answer key" every metric needs? |
| 14 | [Retrieval metrics](docs/concepts/01-rag/14-retrieval-metrics.md) | Precision, recall, @K, hit rate, MRR, NDCG |
| 15 | [Generation and end-to-end metrics](docs/concepts/01-rag/15-generation-metrics.md) | Faithfulness, answer relevancy, correctness |

### 02 – Agentic AI

| # | Page | Key question it answers |
|---|---|---|
| 1 | [What is an agent?](docs/concepts/02-agentic-ai/01-what-is-an-agent.md) | LLM call vs. workflow vs. agent; the agent loop |
| 2 | [Building blocks](docs/concepts/02-agentic-ai/02-building-blocks.md) | Model, instructions, tools, memory, planning, guardrails |
| 3 | [Agentic RAG](docs/concepts/02-agentic-ai/03-agentic-rag.md) | How is it different from classic RAG? |
| 4 | [Use cases](docs/concepts/02-agentic-ai/04-use-cases.md) | Where agents shine, and when NOT to use one |
| 5 | [MCP](docs/concepts/02-agentic-ai/05-mcp.md) | Why a standard for tools? Host, client, server; stdio vs. HTTP |
| 6 | [MCP transports](docs/concepts/02-agentic-ai/06-mcp-transports.md) | stdio or Streamable HTTP? Local or remote server? When to use which |

### 03 – Graph RAG

| # | Page | Key question it answers |
|---|---|---|
| 1 | [What is Graph RAG?](docs/concepts/03-graph-rag/01-what-is-graph-rag.md) | Nodes, edges, facts: when do connections need a graph? |
| 2 | [How Graph RAG works](docs/concepts/03-graph-rag/02-how-graph-rag-works.md) | Extract (structured output), store, query by walking hops |
| 3 | [NetworkX vs. Neo4j](docs/concepts/03-graph-rag/03-networkx-vs-neo4j.md) | In-memory graph or graph database? Cypher basics |

### 04 – Context engineering

| # | Page | Key question it answers |
|---|---|---|
| 1 | [What is context engineering?](docs/concepts/04-context-engineering/01-what-is-context-engineering.md) | What goes into the context window? Lost in the middle; 5 techniques |
| 2 | [Short-term memory](docs/concepts/04-context-engineering/02-short-term-memory.md) | How does a chat "remember"? Sliding window vs. summary |
| 3 | [Long-term memory](docs/concepts/04-context-engineering/03-long-term-memory.md) | What to remember across chats, and how |

### 05 – LLMOps

| # | Page | Key question it answers |
|---|---|---|
| 1 | [Tracing](docs/concepts/05-llmops/01-tracing.md) | How do I see every step my agent took? LangSmith vs. Langfuse |

## 🧪 Modules (code + experiments)

All modules share one pipeline (load → chunk → index → search → LLM) and each changes one step.
**Start with the side-by-side comparison: [modules/README](modules/README.md).**

| # | Module | Notes | Code | Status |
|---|--------|-------|------|--------|
| 01 | RAG | [README](modules/01-rag/README.md) · [test cases](modules/01-rag/test_cases.md) | [1_semantic_rag.py](modules/01-rag/1_semantic_rag.py), [2_eval_rag.py](modules/01-rag/2_eval_rag.py) | 🟡 In progress |
| 02 | Semantic RAG with AST chunking | [README](modules/02-semanticrag-with-ast/README.md) | [1_semantic_rag_ast.py](modules/02-semanticrag-with-ast/1_semantic_rag_ast.py) | 🟡 In progress |
| 03 | Lexical RAG (BM25) | [README](modules/03-lexicalrag/README.md) | [1_bm25_visualization.py](modules/03-lexicalrag/1_bm25_visualization.py), [2_lexicalrag.py](modules/03-lexicalrag/2_lexicalrag.py) | 🟡 In progress |
| 04 | Hybrid RAG (lexical + semantic) | [README](modules/04-hybridrag/README.md) | [1_hybrid_rag.py](modules/04-hybridrag/1_hybrid_rag.py) | 🟡 In progress |
| 05 | Graph RAG (NetworkX + Neo4j) | [README](modules/05-graphrag/README.md) | [1_graphrag.py](modules/05-graphrag/1_graphrag.py), [2_graphrag_neo4j.py](modules/05-graphrag/2_graphrag_neo4j.py) | 🟡 In progress |

<!-- Add a row per module: | 02 | Agents | [README](modules/02-agents/README.md) | ... | ⚪ Not started | -->

## 🔗 References

Good LinkedIn posts, articles and images collected along the way: [docs/references.md](docs/references.md).

## 📁 Repo layout

```
Agentic-System-Design/
├── README.md              ← you are here
├── CLAUDE.md              ← instructions Claude Code reads automatically
├── pyproject.toml, uv.lock← one shared Python environment (uv)
├── .env.example           ← API key names (copy to .env)
├── docs/
│   ├── setup/             ← environment setup, uv guide (commands for beginners)
│   ├── concepts/
│   │   ├── 01-rag/        ← RAG learning path (15 pages)
│   │   ├── 02-agentic-ai/ ← Agentic AI learning path (5 pages)
│   │   ├── 03-graph-rag/  ← Graph RAG learning path (3 pages)
│   │   ├── 04-context-engineering/ ← context window, memory (3 pages)
│   │   └── 05-llmops/     ← tracing (1 page)
│   ├── assets/images/     ← pictures used in the docs (e.g. from LinkedIn posts)
│   ├── templates/         ← template for module READMEs
│   ├── course-roadmap.md  ← the course's 5 sections and what's covered so far
│   ├── project-ideas.md   ← agent project ideas: what is RAG, what is a tool
│   ├── references.md      ← collected posts and articles
│   └── glossary.md        ← terms and definitions
├── modules/               ← one numbered folder per course module (code + notes)
├── sample_data/           ← shared data the exercises run against
└── capstone_project/      ← final capstone project (its own uv env)
```

> 💡 Main diagrams are illustrated SVG images (made by `docs/assets/images/_src/make_diagrams.py`).
> Smaller flow diagrams use **Mermaid**, which GitHub draws as pictures automatically. In VS Code, install
> the "Markdown Preview Mermaid Support" extension to see them in the preview.
