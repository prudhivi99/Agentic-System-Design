# 2. Short-term memory

> ⏱ 20 min · Prerequisites: [What is context engineering?](01-what-is-context-engineering.md) · [← What is context engineering?](01-what-is-context-engineering.md) · [Learning path](README.md) · [Next: Long-term memory →](03-long-term-memory.md)

## In one sentence

**Short-term memory (STM) is the conversation history of one chat (thread / session /
conversation), which the app sends to the LLM again with every new message.**

## Why do we need it?

### 1. LLMs are stateless

An LLM remembers **nothing** between calls. Every call starts from zero. If it seems to remember
what you said earlier, that's because **your app sent the earlier messages again**:

![With earlier messages resent the LLM knows the user's name; without history it doesn't](../../assets/images/04-context-engineering/stateless-llm.svg)

So "memory" is really: **the app keeps a list of messages and resends it every time.**

> 💡 Our modules have no memory between questions: each question starts a fresh `messages` list.
> That's why follow-ups like "and what about the other one?" don't work there.

### STM vs. LTM

![Short-term memory is the history within one chat thread; long-term memory holds facts across all chats](../../assets/images/04-context-engineering/stm-vs-ltm.svg)

| | Short-term memory (STM) | Long-term memory (LTM) |
|---|---|---|
| Scope | **Within** one chat / session / thread | **Across** all chats |
| Contains | The messages of this conversation | Facts and preferences about the user ([next page](03-long-term-memory.md)) |
| Example | "Add a BM25 retriever" → later "now add RRF to **it**" | "Prefers Python", in every new chat |

## Where to keep the history: RAM or persistence

```
 Thread "AI project"  →  [msg1, msg2, msg3, …]     ← one list per thread
 Thread "fitness"     →  [msg1, msg2, …]
```

| Store | How | Restart the app? | Good for |
|---|---|---|---|
| **In memory (RAM)**: a Python list or cache | Fast and simple | ❌ **Messages are lost** | Demos, tests |
| **Persisted**: SQLite, Postgres, Redis… | Saved per **thread id** | ✅ Still there | Real apps |

In LangChain/LangGraph this is called a **checkpointer**. You give each conversation a
`thread_id`, and the agent saves and reloads that thread's messages for you:

```python
from langgraph.checkpoint.memory import InMemorySaver      # RAM; SqliteSaver for a file on disk
agent = create_agent(llm, tools=[...], checkpointer=InMemorySaver())
agent.invoke({"messages": [...]}, {"configurable": {"thread_id": "ai-project"}})
```

(`SqliteSaver` comes from the extra package `langgraph-checkpoint-sqlite`.)

## The problem: the list keeps growing

Every message is resent on every call, so a long chat means:

```
 message 1:     send   1 message
 message 100:   send 100 messages
 message 1000:  send 1000 messages   → too big, slow, costly, and the middle gets lost
```

So you need to **keep the history small**. These are the context techniques from page 1, applied
to the history.

![Three ways to shrink chat history: sliding window, summarize, summary plus sliding window](../../assets/images/04-context-engineering/history-strategies.svg)

### 1. Sliding window: keep only the last N messages

```
 [m1][m2][m3][m4][m5][m6] [m7][m8][m9][m10]   → send only the last 4
  ✗   ✗   ✗   ✗   ✗   ✗
```

✅ Simple, free, predictable size. ❌ **Loss of context:** anything older is forgotten completely,
even an important early instruction ("always answer in Python").

### 2. Summarize: replace the history with a summary

An LLM reads the old messages and writes a short summary, which replaces them.

✅ Keeps the gist of a 1,000-message chat. ❌ **Extra LLM call** (cost and time), and the summary
**may drop key facts** (an exact number, a name).

### 3. Summary + sliding window: the common choice

```
 [ summary of m1–m8 ]  [m9][m10][m11][m12]
   old part: compressed   recent part: word for word
```

✅ Old context survives (roughly), recent messages stay exact. LangChain's
`SummarizationMiddleware` does exactly this: when the history gets too long, it summarizes the
older messages and keeps the latest ones (20 by default) as they are.

### More ways to pick what to send

| Strategy | Idea | Technique |
|---|---|---|
| **RAG over the history** | Store past messages in a vector DB; retrieve only the ones relevant to the new question | Selection |
| **Group related messages** | Keep messages about the same topic together; send only the relevant group | Selection |
| **LLM picks relevant messages** | Ask an LLM "which earlier messages matter for this question?" | Selection (costs a call) |
| **Extract key facts** | Pull facts out of the chat ("user's project uses LangChain") and keep those, not the messages | Compression |
| **Hierarchical store** | Summaries of summaries, like RAPTOR | Compression |
| **Graph-based memory** | Store facts from the chat as a graph (like [Graph RAG](../03-graph-rag/01-what-is-graph-rag.md#what-is-a-fact)) | Compression + selection |

### Which one to choose?

| Chat length | Start with |
|---|---|
| Short (under ~20 messages) | Send everything |
| Medium | Sliding window |
| Long, early details matter | Summary + sliding window |
| Very long, or questions jump between old topics | RAG over the history |

## In our capstone

my_claude now has exactly this: a **SQLite checkpointer** (persistence, so a restart keeps the
chat) and one **`thread_id` per session** (`/new_session`, `/switch`, `/session`). The follow-up
*"What are the functions inside it?"* works because the earlier messages are loaded again.
Walkthrough with diagrams, and the lines not to forget: [my_claude: short-term memory](../../../capstone_project/docs/memory.md).

## Common beginner mistakes

| Mistake | Reality |
|---|---|
| "The model remembers our chat" | The **app** resends the history. The model is stateless. |
| "Keeping history in a Python list is fine" | Until the app restarts and every conversation is gone. Persist it. |
| "A sliding window is always enough" | It silently forgets early instructions and facts. |
| "Summaries are lossless" | They can drop exact numbers and names. Keep recent messages word for word. |

## Check yourself

<details>
<summary>1. Why does an LLM "remember" your name in the same chat but not in a new one?</summary>

Within a chat, the app resends the earlier messages (short-term memory). A new chat starts a new
message list, so unless there's long-term memory, the name isn't sent.
</details>

<details>
<summary>2. Your chatbot forgets everything when the server restarts. What's wrong?</summary>

The history is kept only in RAM. Persist it per thread (e.g. SQLite or Postgres via a checkpointer).
</details>

<details>
<summary>3. A user set a rule in message 2 ("answer in Python"). At message 300 it's ignored. Why, and what helps?</summary>

A sliding window dropped message 2. Use summary + sliding window (the summary keeps the rule), or
store the rule as long-term memory / in the system prompt.
</details>

---

[← What is context engineering?](01-what-is-context-engineering.md) · [Back to learning path](README.md) · [Next: Long-term memory →](03-long-term-memory.md)
