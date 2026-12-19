# Glossary

Add terms as they come up in the course. Keep definitions to one or two lines, and link to the
page that explains the term in depth.

| Term | Meaning |
|---|---|
| **LLM** | Large Language Model: predicts text; knows only what it was trained on plus what's in the prompt. |
| **Context window** | How much text (tokens) the model can read in one request. |
| **RAG** | Retrieval-Augmented Generation: retrieve relevant data, put it in the prompt, then generate. See [Why RAG?](concepts/01-rag/01-why-rag.md). |
| **Chunk** | A small piece of a document, the unit that gets embedded and retrieved. |
| **Chunk overlap** | Characters shared between neighbouring chunks, so ideas aren't cut in half. |
| **Embedding** | A vector of numbers representing the meaning of text; similar meaning → nearby vectors. |
| **Vector store / vector DB** | Database that finds the nearest vectors to a query (e.g. Chroma). |
| **Top-k** | How many of the most similar chunks to retrieve (`k=5`). |
| **Retriever** | Component that takes a query and returns relevant chunks. |
| **Semantic search** | Search by meaning, not exact words. |
| **Keyword / lexical search** | Search by exact words (grep, BM25). See [Lexical search and BM25](concepts/01-rag/08-lexical-search-and-bm25.md). |
| **Hybrid RAG** | A retrieval architecture that runs several retrieval strategies (e.g. lexical + semantic) and merges their results. "Hybrid search" usually means lexical + semantic. See [Hybrid RAG](concepts/01-rag/10-hybrid-rag.md). |
| **Agent** | An LLM in a loop that decides which tools to call and when, until the task is done. See [What is an agent?](concepts/02-agentic-ai/01-what-is-an-agent.md). |
| **Tool** | A function the agent can call (search, API, run code). |
| **Agentic search** | The agent explores data itself with tools (grep, read file) instead of a pre-built index. |
| **Agentic RAG** | An agent that uses retrieval as one of its tools. See [Agentic RAG](concepts/02-agentic-ai/03-agentic-rag.md). |
| **Grounding** | Making answers rely on retrieved sources rather than model memory. |
| **Hallucination** | A confident answer that isn't supported by facts or sources. |
| **Golden dataset (eval set)** | Real questions with manually checked right answers and relevant chunks: the answer key every metric compares against. See [The golden dataset](concepts/01-rag/13-golden-dataset.md). |
| **Retrieval hit** | The chunk with the answer was in the top-k. A file can be a hit while the exact chunk is missed. |
| **Query rewriting** | The agent turns your question into its own search query before calling the retriever. |
| **Distance score** | How far a chunk's vector is from the query's vector. Lower = more similar (Chroma's default). |
| **Max sequence length** | Most tokens an embedding model reads (MiniLM: 256). Anything longer is silently cut off before embedding. |
| **Vector** | A list of numbers. An embedding is a vector. See [Embeddings](concepts/01-rag/03-embeddings.md). |
| **Dimensions** | How many numbers are in a vector (MiniLM: 384). |
| **Cosine similarity** | Similarity measured by the angle between two vectors. Higher = more similar (max 1.0). |
| **Embedding model** | The model that turns text into vectors (e.g. `all-MiniLM-L6-v2`). Not the same model as the LLM. |
| **chunk_size** | Maximum size of one chunk; characters in our splitter, tokens in some tools. See [Chunk size and k](concepts/01-rag/04-chunk-size-and-k.md). |
| **Separators** | The places a splitter prefers to cut (`class`, `def`, blank line, newline…). See [Chunking](concepts/01-rag/02-chunking.md). |
| **Reranker** | A second, more careful model that reads the question and each retrieved chunk together and re-sorts them. See [Advanced RAG patterns](concepts/01-rag/11-advanced-rag-patterns.md). |
| **Long context** | Sending the whole document in the prompt instead of retrieving pieces. |
| **Fine-tuning** | Training a model further on your examples. Good for behavior/style, poor for facts. |
| **Token** | The unit LLMs read and charge by; roughly ¾ of an English word. Code often uses more tokens per character. |
| **Workflow / chain** | Fixed steps written in code, always in the same order. See [What is an agent?](concepts/02-agentic-ai/01-what-is-an-agent.md). |
| **ReAct** | The common agent loop: Reason (think) → Act (call a tool) → Observe (read result), repeated. In the 8-step tool call: Reason = step 3, Act = steps 4–5, Observe = step 6 (see [Building blocks](concepts/02-agentic-ai/02-building-blocks.md)). |
| **System prompt** | Instructions that tell the LLM its role, rules and output format. |
| **Short-term memory (STM)** | The conversation history of one chat / thread, resent to the LLM each call. See [Short-term memory](concepts/04-context-engineering/02-short-term-memory.md). |
| **Long-term memory (LTM)** | Facts, preferences, episodes and skills kept across chats, retrieved when relevant. See [Long-term memory](concepts/04-context-engineering/03-long-term-memory.md). |
| **Guardrail** | A limit or check around an agent: max steps, human approval, allowed tools. |
| **Human in the loop** | A person approves or corrects the agent's actions before they take effect. |
| **Multi-agent system** | Several specialised agents working together, usually coordinated by a planner. |
| **Tracing** | Recording every LLM call and tool call so you can debug the agent (e.g. LangSmith). See [Tracing](concepts/05-llmops/01-tracing.md). |
| **Trace / span** | A trace is one whole run (one `/ask`); a span is one step inside it (an LLM call, a tool call). Spans nest into a tree. See [Tracing](concepts/05-llmops/01-tracing.md). |
| **LangSmith** | The LangChain team's tracing and eval platform; traces usually go to their cloud. See [Tracing](concepts/05-llmops/01-tracing.md). |
| **Langfuse** | An open-source tracing platform you can self-host, so traces stay on your own machines. See [Tracing](concepts/05-llmops/01-tracing.md). |
| **LLMOps** | Running LLM apps for real: tracing, evals, cost, releases. See [LLMOps](concepts/05-llmops/README.md). |
| **AST (Abstract Syntax Tree)** | Code turned into a tree of its parts (classes, functions, `if`s…), keeping meaning and dropping formatting. See [Chunking code with AST](concepts/01-rag/07-chunking-code-with-ast.md). |
| **AST node** | One part of the tree, e.g. `ClassDef`, `FunctionDef`, `If`. Knows its type and the lines where it starts and ends. |
| **Parser** | The program that reads code and builds the AST (Python: `ast.parse`). |
| **Decorator** | A `@something` line above a class or function, e.g. `@dataclass`. Not part of the node's source segment in Python's `ast`. |
| **tree-sitter** | A tool that builds syntax trees for many languages (JavaScript, Java, Go…), not just Python. |
| **Linter / static analysis** | Tools that find bugs and style problems by inspecting the code's AST without running it (e.g. Ruff, pylint). |
| **BM25 (Best Matching 25)** | A formula that scores how well a document matches query words, using term frequency, word rarity and document length. Default in Elasticsearch, OpenSearch and Solr. |
| **Inverted index** | A lookup from each word to the list of documents containing it (like a book's index). Makes keyword search fast. |
| **Tokenizer (for search)** | Splits text into the words that get indexed and matched (lowercasing, dropping punctuation, splitting `snake_case`). |
| **Stop words** | Very common words ("the", "how", "is") that are dropped because they match almost everything. |
| **Term frequency (TF)** | How often a word appears in a document. More is better, with diminishing returns. |
| **IDF (Inverse Document Frequency)** | Word rarity: words found in few documents count more. |
| **Lexical gap** | When the query and the document use different words for the same idea ("bill" vs. "invoice"), so keyword search misses it. |
| **Reciprocal Rank Fusion (RRF)** | Merging ranked lists by giving each item `weight / (60 + rank)` points per list and adding them up. Uses ranks, not scores. |
| **Query routing** | Choosing which search or data source to use for each question, often done by the LLM (agentic RAG). |
| **Graph RAG** | Retrieval over a knowledge graph (entities and their relationships) instead of text chunks. |
| **EnsembleRetriever** | LangChain's retriever that runs several retrievers and merges their results with weighted RRF (module 04). |
| **Middleware (agent)** | Code that runs around each LLM or tool call, e.g. to limit how many calls an agent may make (module 04's guardrails) or to summarize old messages before each LLM call (my_claude). Passed as `create_agent(..., middleware=[...])`. |
| **Data ingestion** | The "prepare" half of RAG: load, chunk, embed and store documents before any question is asked. |
| **Agentic chunking** | An LLM decides where each chunk starts and ends. |
| **Query transformation** | Changing the question before searching: rewriting, multi-query, HyDE. |
| **Multi-query** | The LLM writes several versions of the question; each is searched and the results merged. |
| **HyDE (Hypothetical Document Embeddings)** | Search with an LLM-written *fake answer* instead of the question, because answers look like the documents. |
| **Corrective RAG (CRAG)** | An evaluator grades the retrieved chunks; bad ones are replaced, e.g. by a web search. |
| **Self-RAG** | The model decides when to retrieve and critiques whether its own answer is relevant, supported and useful. |
| **LLM as judge** | Using an LLM call to check another LLM's answer (e.g. "is this supported by the sources?"). |
| **RAPTOR** | Builds a tree of summaries (summaries of chunk groups, then summaries of those) so big-picture questions can be answered. |
| **Latency** | How long the user waits for an answer. Every extra RAG step adds some. |
| **Ground truth** | The known right answer (or right chunks) for a question, from the golden dataset. |
| **Precision** | Of the chunks returned, the share that is useful. How *clean* the results are. See [Retrieval metrics](concepts/01-rag/14-retrieval-metrics.md). |
| **Recall** | Of all useful chunks, the share that was returned. How *complete* the results are. |
| **Recall@K / Precision@K** | Recall and precision counted only inside the top K results. |
| **Hit rate (Hit@K)** | 1 if any useful chunk is in the top K, else 0; averaged over questions. Ignores position. |
| **Rank** | A result's position in the returned list (1 = first). |
| **MRR (Mean Reciprocal Rank)** | Average of 1 ÷ (rank of the first useful chunk) over all questions. |
| **NDCG** | Ranking quality with graded usefulness: rewards putting the most useful chunks first. 1.0 = perfect order. |
| **Graded relevance** | Usefulness as a score (e.g. 0–3) instead of just yes/no. Needed for NDCG. |
| **Faithfulness** | Share of the answer's claims that are supported by the retrieved chunks. Catches hallucination. See [Generation metrics](concepts/01-rag/15-generation-metrics.md). |
| **Answer relevancy** | Whether the answer addresses the question that was asked. Catches drift. |
| **Factual correctness** | Whether the answer matches the golden answer. End-to-end metric. |
| **Context precision / context recall** | LLM-judged versions of precision and recall for the retrieved chunks (e.g. in RAGAS). |
| **RAGAS** | A popular open-source library for RAG evaluation metrics and synthetic test data. |
| **Eval (evaluation)** | Measuring a RAG system's quality with numbers against a golden dataset. Sits outside the pipeline and runs when you change something. See [Where does eval fit?](concepts/01-rag/12-why-evaluation-metrics.md#where-does-eval-fit-outside-the-pipeline) |
| **Offline / online eval** | Offline: run the golden dataset while building. Online: check samples of real production answers. |
| **Regression** | Something that worked before and broke after a change. The golden dataset catches regressions. |
| **Dense retrieval** | Search with embeddings (vectors where every number is used). Another name for semantic search. |
| **Sparse retrieval** | Search with word counts (each document uses only a few of all possible words). Another name for lexical search / BM25. |
| **Dense vs. sparse vector** | Dense: a fixed list of numbers, all used (an embedding, e.g. 1,536 numbers). Sparse: only the words present in a text, each with a weight; the rest are zero and not stored. See [Vector stores](../capstone_project/docs/vector-stores.md#a--what-is-stored). |
| **Qdrant** | A vector database server (cloud or Docker). Can store dense and sparse vectors together and do hybrid search with RRF built in. See [ChromaDB vs. Qdrant](../capstone_project/docs/vector-stores.md#part-1--chromadb-vs-qdrant). |
| **Collection** | A named set of stored items in a vector database, like a table. my_claude uses one per project (and per mode in Qdrant). |
| **Point** (Qdrant) | One stored item in Qdrant: an id, its vectors and a payload (our chunk text + file, name, lines). |
| **Candidates** | The first, wide set of results from one or more retrievers, before fusion and reranking. |
| **DeepEval** | An open-source library for evaluating LLM apps, including RAG metrics such as faithfulness. |
| **Graph RAG** | RAG that stores relationships as a graph and answers by following them. See [Graph RAG](concepts/03-graph-rag/README.md). |
| **Knowledge graph** | Facts stored as nodes (things) connected by labelled edges (relationships). |
| **Node / edge** | A thing in a graph / a labelled arrow between two things. |
| **Fact / triple** | The smallest piece of knowledge in a graph: (subject, predicate, object), e.g. (`complete_task`, `CALLS`, `get_current_user`). One fact = one arrow. See [What is a fact?](concepts/03-graph-rag/01-what-is-graph-rag.md#what-is-a-fact) |
| **Hop** | One step along an edge. "Walk 2 hops" = everything within two steps. |
| **Entity extraction** | Pulling the names of things (classes, people, products) out of text, often with an LLM. |
| **Structured output** | Making an LLM fill in a fixed schema (e.g. a Pydantic model) instead of writing free text. See [How Graph RAG works](concepts/03-graph-rag/02-how-graph-rag-works.md). |
| **Pydantic** | A Python library for typed data models; used to define structured-output schemas and check types. |
| **NetworkX** | A Python library for graphs in memory. |
| **Neo4j / Amazon Neptune** | Graph databases: store graphs on disk, at scale. |
| **Cypher** | Neo4j's query language: `MATCH (a)-[:CALLS]->(b) RETURN b`. |
| **Agent as a tool** | One agent called as a tool by another agent; the basis of multi-agent systems. |
| **Context engineering** | Choosing what goes into the LLM's context window, how much, and in what order. See [What is context engineering?](concepts/04-context-engineering/01-what-is-context-engineering.md) |
| **Lost in the middle** | LLMs use the start and end of a long context best and often miss the middle. |
| **Primacy / recency effect** | Information at the start / end of a long prompt is used best. |
| **Context expansion / selection / compression / pruning / ordering** | The 5 context techniques: add, pick, shrink, remove, arrange. |
| **Stateless** | Remembers nothing between calls. LLMs are stateless; apps resend the history. |
| **Thread (session)** | One conversation; short-term memory is kept per thread id (`{"configurable": {"thread_id": ...}}`). See [my_claude memory](../capstone_project/docs/memory.md). |
| **Sliding window** | Keep only the last N messages of a chat. |
| **Checkpointer** | LangGraph's short-term memory: after every step it saves a snapshot (checkpoint) of each thread's messages (in RAM or a database), and loads it on the next call with the same thread id. Passed as `create_agent(..., checkpointer=...)`. See [my_claude memory](../capstone_project/docs/memory.md). |
| **Store (LangGraph)** | LangGraph's long-term memory storage, shared across threads. |
| **Episodic / procedural memory** | Memory of past events / of how to do things (skills). |
| **RAG pipeline** | The fixed sequence of RAG steps: prepare (load, chunk, embed, store) once, then answer (search, top k, prompt, LLM) per question. See [the pipeline](concepts/01-rag/README.md#the-whole-idea-on-one-page-the-rag-pipeline). |
| **uv** | A tool that installs Python packages, keeps one environment per project and runs scripts (replaces pip + venv, or Poetry). See [uv for beginners](setup/uv.md). |
| **Virtual environment (`.venv`)** | A folder with a project's own Python and packages, so projects don't clash. Never committed. See [uv for beginners](setup/uv.md). |
| **Lock file (`uv.lock`)** | The exact version of every installed package, so everyone gets the same setup. Committed. See [uv for beginners](setup/uv.md). |
| **Editable install** | Installing a project so it runs your source files directly: code changes show up without reinstalling. See [uv for beginners](setup/uv.md). |
| **MCP (Model Context Protocol)** | A standard way for agent apps to find and call tools: tools are written once as MCP servers and work with any MCP app. See [MCP](concepts/02-agentic-ai/05-mcp.md). |
| **MCP host / client / server** | Host = the app with the LLM; client = a connector inside the host, one per server; server = a program that exposes a list of tools. See [MCP](concepts/02-agentic-ai/05-mcp.md). |
| **JSON-RPC** | A simple format for "call this method with these arguments" messages in JSON; MCP uses it (`tools/list`, `tools/call`). See [MCP](concepts/02-agentic-ai/05-mcp.md). |
| **Transport (MCP)** | The "wire" between an MCP client and server: **stdio** (a local program, talking through standard input/output) or **Streamable HTTP** (a server at a URL). See [MCP](concepts/02-agentic-ai/05-mcp.md) and [MCP transports](concepts/02-agentic-ai/06-mcp-transports.md). |
| **stdio** | "Standard input/output": the three pipes every program has (stdin in, stdout out, stderr for logs). The stdio MCP transport sends one JSON line per message through them. See [MCP transports](concepts/02-agentic-ai/06-mcp-transports.md#1-stdio-the-server-is-a-program-on-your-computer). |
| **Streamable HTTP** | The MCP transport for servers at a URL: the client POSTs JSON; the answer is one JSON reply or a stream of events. Replaced the older "HTTP+SSE" transport in 2025. See [MCP transports](concepts/02-agentic-ai/06-mcp-transports.md#2-streamable-http-the-server-lives-at-a-url). |
| **Local / remote MCP server** | Local: the server program runs on your computer (usually started by the host, stdio). Remote: it runs on another computer and you reach it at a URL (Streamable HTTP). It's about where the server runs, not where its tools' work happens. See [MCP transports](concepts/02-agentic-ai/06-mcp-transports.md#4-local-or-remote-ask-where-the-server-runs). |
| **MCP session** | One open connection between an MCP client and a server, from the hello (`initialize`) until it's closed. Over HTTP the server names it with an `mcp-session-id`; my_claude keeps one session per server open for the whole run. See [MCP in my_claude](../capstone_project/docs/mcp.md#4-why-the-servers-keep-running). |
| **Skill** | A packaged set of instructions (and maybe scripts) that teaches an agent how to do a kind of task. Know-how, where MCP gives abilities. See [MCP vs. skills](concepts/02-agentic-ai/05-mcp.md#mcp-vs-skills-a-quick-note). |
| **Summarization (memory)** | Replacing old chat messages with one short summary so the history stays small but keeps the gist. See [my_claude memory § 5](../capstone_project/docs/memory.md#5-summarizing-long-chats-why-summarizationmiddleware). |
