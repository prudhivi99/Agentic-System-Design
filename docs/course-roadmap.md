# Course roadmap

The course has 5 sections. This page tracks each topic and links to where it's covered in this repo.

![The course has 5 sections: Foundation and Knowledge Systems, Context Engineering, Agent Systems and Harness Engineering, Production AI and LLMOps, and the AI coding agent capstone](assets/images/course/course-roadmap.svg)

**Status:** ✅ covered · 🟡 partly covered · ⚪ not started

> Update the status as you go. When a topic gets its own page or module, link it here.
> New to AI? Read [AI basics](concepts/00-ai-basics/README.md) first: it's the foundation for every section.

## 1. Foundation + Knowledge Systems (weeks 1–2)

| Topic | Status | Where |
|---|---|---|
| Retrieval fundamentals: embeddings, chunking, vector search | ✅ | [Chunking](concepts/01-rag/02-chunking.md), [Embeddings](concepts/01-rag/03-embeddings.md), [Chunk size and k](concepts/01-rag/04-chunk-size-and-k.md), [AST chunking](concepts/01-rag/07-chunking-code-with-ast.md), [module 01](../modules/01-rag/README.md), [module 02](../modules/02-semanticrag-with-ast/README.md) |
| Lexical, semantic and hybrid retrieval | ✅ | [Lexical search and BM25](concepts/01-rag/08-lexical-search-and-bm25.md), [Semantic vs. lexical](concepts/01-rag/09-semantic-vs-lexical.md), [Hybrid RAG](concepts/01-rag/10-hybrid-rag.md), modules [03](../modules/03-lexicalrag/README.md) and [04](../modules/04-hybridrag/README.md); also [Graph RAG](concepts/03-graph-rag/README.md) and [module 05](../modules/05-graphrag/README.md) |
| Vector databases, ANN, FAISS, HNSW | ⚪ | |
| Production RAG architecture | ⚪ | |
| Advanced RAG patterns | 🟡 | [Advanced RAG patterns](concepts/01-rag/11-advanced-rag-patterns.md) (RAPTOR, HyDE, reranking, CRAG, Self-RAG), [Hybrid RAG](concepts/01-rag/10-hybrid-rag.md); concepts only, no code yet |
| Metadata filtering and access control | 🟡 | [When to use RAG](concepts/01-rag/05-when-to-use-rag.md) (permissions); module 02 stores `type` / `name` metadata |
| Freshness, incremental indexing, multi-tenant retrieval | ⚪ | |
| RAG debugging and optimization | ✅ | [Chunk size and k](concepts/01-rag/04-chunk-size-and-k.md) (incl. the k=1 vs. k=4 example), [debugging wrong answers](concepts/01-rag/11-advanced-rag-patterns.md#users-say-the-answers-are-wrong-what-would-you-do) |
| RAG evals | ✅ | [Testing a RAG system](concepts/01-rag/06-evaluating-rag.md); Part D: [why metrics](concepts/01-rag/12-why-evaluation-metrics.md), [golden dataset](concepts/01-rag/13-golden-dataset.md), [retrieval metrics](concepts/01-rag/14-retrieval-metrics.md), [generation metrics](concepts/01-rag/15-generation-metrics.md); [test cases](../modules/01-rag/test_cases.md) (metrics not yet automated) |

## 2. Context Engineering

Learning path: [context engineering](concepts/04-context-engineering/README.md) (concepts; no code module yet).

| Topic | Status | Where |
|---|---|---|
| Context architecture and context assembly | ✅ | [What is context engineering?](concepts/04-context-engineering/01-what-is-context-engineering.md) (what goes in the window) |
| Short-term and long-term memory | ✅ | [Short-term memory](concepts/04-context-engineering/02-short-term-memory.md), [long-term memory](concepts/04-context-engineering/03-long-term-memory.md) |
| Semantic and user preference memory | ✅ | [Long-term memory](concepts/04-context-engineering/03-long-term-memory.md) (preferences, facts, episodes, skills) |
| Token budgeting and context optimization | 🟡 | [The 5 techniques](concepts/04-context-engineering/01-what-is-context-engineering.md#the-5-techniques), [chunk size and k](concepts/01-rag/04-chunk-size-and-k.md) |
| Context compression and summarization | ✅ | [Short-term memory](concepts/04-context-engineering/02-short-term-memory.md) (sliding window, summary, both) |
| Selective context loading | 🟡 | [Selection](concepts/04-context-engineering/01-what-is-context-engineering.md#the-5-techniques), [RAG over history](concepts/04-context-engineering/02-short-term-memory.md#more-ways-to-pick-what-to-send) |
| Managing stale or conflicting context | 🟡 | [Pruning](concepts/04-context-engineering/01-what-is-context-engineering.md#the-5-techniques), [keeping LTM clean](concepts/04-context-engineering/03-long-term-memory.md#keep-it-clean-pruning) |

## 3. Agent Systems + Harness Engineering (week 4, current)

| Topic | Status | Where |
|---|---|---|
| Agent architectures and execution patterns | 🟡 | [What is an agent?](concepts/02-agentic-ai/01-what-is-an-agent.md) (the ReAct loop), [agent as a tool](concepts/02-agentic-ai/03-agentic-rag.md#an-agent-can-be-a-tool-of-another-agent) |
| Harness engineering: skills and execution environments | ⚪ | |
| Tool calling and function orchestration | 🟡 | [Building blocks § tools](concepts/02-agentic-ai/02-building-blocks.md) (the 8-step tool-call flow, animated) |
| MCP and tool interoperability | ✅ | [MCP](concepts/02-agentic-ai/05-mcp.md): host, client, server · [Transports](concepts/02-agentic-ai/06-mcp-transports.md): stdio vs. HTTP, local vs. remote · in the capstone: [MCP in my_claude](../capstone_project/docs/mcp.md) |
| Tool reliability and fallback handling | ⚪ | |
| Multi-agent architectures | 🟡 | [Use cases § multi-agent](concepts/02-agentic-ai/04-use-cases.md), [agent as a tool](concepts/02-agentic-ai/03-agentic-rag.md#an-agent-can-be-a-tool-of-another-agent) |
| Human approvals and state persistence | 🟡 | [Building blocks § guardrails](concepts/02-agentic-ai/02-building-blocks.md); call limits in [module 04](../modules/04-hybridrag/README.md) |

## 4. Production AI Engineering / LLMOps

| Topic | Status | Where |
|---|---|---|
| Long-running agentic workflows | ⚪ | |
| Observability, tracing and debugging | 🟡 | [Tracing: LangSmith vs. Langfuse](concepts/05-llmops/01-tracing.md); LangSmith key is ready in `.env.example`; [debugging with breakpoints](../capstone_project/docs/code-walkthrough.md) |
| Automated eval pipelines | 🟡 | [2_eval_rag.py](../modules/01-rag/2_eval_rag.py) (manual runs today) |
| LLMOps and release workflows | ⚪ | |
| Cost optimization and token economics | ⚪ | |
| Prompt caching and semantic caching | ⚪ | |
| Model routing and model ensembles | ⚪ | |
| Reliability, security and guardrails | ⚪ | |

## 5. End-to-End System Design Capstones

| Topic | Status | Where |
|---|---|---|
| Design an AI coding agent | 🟡 | [my_claude](../capstone_project/README.md): [architecture](../capstone_project/docs/architecture.md), [design decisions](../capstone_project/docs/decisions.md) |
| Implement an AI coding agent | 🟡 | Phases 1–3 done (indexing, `/ask` agent, hybrid search with Qdrant: [vector stores](../capstone_project/docs/vector-stores.md)); [build roadmap](../capstone_project/docs/roadmap.md) |
| Production architecture discussions across real-world AI applications | 🟡 | [Agent project ideas](project-ideas.md): trading agent, wealth advisor, infra SaaS |

> 💡 Modules 01 and 02 already do RAG over a codebase (`sample_project`). That's the
> "find the right code" part of an AI coding agent.
