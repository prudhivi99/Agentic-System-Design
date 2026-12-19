# 1. What is an LLM?

> ⏱ 15 min · Prerequisites: none, this is the very first page · [← Learning path](README.md) · [Next: The big map →](02-the-big-map.md)

## In one sentence

**An LLM (Large Language Model) is a program that has read a huge amount of text and learned
one skill: given some text, guess what comes next. ChatGPT, Claude and GPT-4o are LLMs.**

## Why do we need to know this?

Everything else in this repo (RAG, memory, tools, agents, MCP) exists because of **what an LLM
can and can't do**. If you know how it works inside, the rest feels obvious instead of magic:

| If you think an LLM… | You'll be surprised when… | The truth (this page) |
|---|---|---|
| "knows everything" | It invents a function that isn't in your code | It only knows what it read in training, plus what you send it |
| "remembers our chat" | Your app forgets the last question | Each call starts from zero; the **app** re-sends the history |
| "can open files and run code" | It says "I've updated the file" but nothing changed | It can only write text; an **app** has to do the actions |

## How it works

### 1. It guesses the next piece, again and again

![An LLM gets 'The capital of France is', scores every possible next piece, adds the most likely one ('Paris'), then repeats with the longer text](../../assets/images/00-ai-basics/llm-next-word.svg)

1. You give it some text (the **prompt**).
2. It scores every possible next piece: how likely is each one?
3. It adds a likely piece to the text.
4. It repeats with the longer text, until the answer is finished.

A whole answer, a whole Python function, is written this way, one small piece at a time. It
learned which piece usually comes next by reading a huge amount of text during **training**
(books, websites, code). Training happens once, before you ever use it, and costs millions.

> 🧠 **So is it "thinking"?** It's predicting text very, very well. Because it read so much
> code and explanation, good predictions *look* like reasoning, and are often right. But it has
> no way to check a fact on its own. Keep that in mind for everything below.

### 2. Tokens: the pieces it reads and writes

An LLM doesn't see letters or whole words. It sees **tokens**: common words are one token,
rare or long words are split into several. A rough rule: **1 token ≈ ¾ of an English word**,
and code usually needs more tokens than plain English.

```
 Text:    "How many tasks can a free user create?"
 Tokens:  [How] [ many] [ tasks] [ can] [ a] [ free] [ user] [ create] [?]     ← illustrative split
```

Why you should care about tokens:

| Thing | Measured in tokens | Example from our repo |
|---|---|---|
| **Price** | You pay per token sent **and** received | my_claude sends ~7,300 tokens of tool descriptions on every call ([details](../../../capstone_project/docs/mcp.md)) |
| **Size limit** | The context window (next section) | Long chats must be summarized to fit ([memory](../04-context-engineering/02-short-term-memory.md)) |
| **Speed** | Longer answers take longer | One token is written at a time (section 1) |

### 3. The context window: all it can see at once

The **context window** is everything the LLM reads in one call. **Nothing outside it exists for
the model.** It's big today (GPT-4o reads up to 128,000 tokens, roughly a 300-page book), but
never "everything".

```
 ┌──────────────── one LLM call = one context window ────────────────┐
 │ system:    "You are a helpful assistant."          ← the rules     │
 │ user:      "What does AuthService do?"             ← your question │
 │ assistant: (it writes its answer here)                             │
 └────────────────────────────────────────────────────────────────────┘
      your codebase, your docs, yesterday's chat:  NOT in here → it can't see them
```

A call is a list of **messages**, each with a **role**:

| Role | Who writes it | Example |
|---|---|---|
| `system` | You, the developer | "You are a coding assistant. Always cite file names." |
| `user` | The person using the app | "What does AuthService do?" |
| `assistant` | The LLM | "AuthService handles register, login and logout…" |
| `tool` | Your app, after running a tool (see [agents](../02-agentic-ai/01-what-is-an-agent.md)) | The 5 code chunks a search returned |

### 4. It remembers nothing between calls

Each call is **brand new**. The LLM keeps nothing from the call before. Our module 06 shows it:

| Script | What it sends on each call | Ask "My name is Sam", then "What's my name?" |
|---|---|---|
| [`1_stateless.py`](../../../modules/06-memory/1_stateless.py) | Only the new message | It can't know: the first message isn't in the second call |
| [`2_stm_ram.py`](../../../modules/06-memory/2_stm_ram.py) | **The whole chat so far** (a Python list that grows) | "Sam": the app re-sent the first message |

So when a chat app "remembers", it's the **app** re-sending the history every time. The model
itself is **stateless**. ([Short-term memory](../04-context-engineering/02-short-term-memory.md)
explains how to do this well.)

### 5. What it knows, and when it makes things up

An LLM knows two things only:

1. What it read in **training**, up to a **cutoff date**. Public text, not your company's.
2. What's in the **context window** right now.

Ask about anything else (your code, today's sales) and it can't say "let me check". It
predicts the most likely-sounding text, and that can be a confident, wrong answer: a
**hallucination**. It's not lying; it's doing its one job, continuing text, without the facts.

### 6. Using an LLM from code

You don't run the model on your laptop. A company (OpenAI, Anthropic…) runs it, and you send it
messages over the internet with an **API key** (a password that also bills you). In this repo
that's two lines:

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)   # module 01; temperature=0 = (almost) always pick the likeliest piece
reply = llm.invoke([{"role": "user", "content": "What is RAG?"}])
```

The key lives in a `.env` file that is never committed (see [setup](../../setup/environment.md)).

### What an LLM is good at, and bad at

| Good at ✅ | Bad at ❌ (alone) |
|---|---|
| Explaining, summarizing, rewriting text | Knowing **your** data or anything after its cutoff |
| Writing and reading code | Remembering past conversations |
| Following instructions in the prompt | Doing things: reading files, running code, sending emails |
| Picking the right step from a list of options | Saying "I don't know" instead of guessing |

The right column is the to-do list for the rest of this repo. The [next page](02-the-big-map.md)
shows which topic fixes which gap.

## Common beginner mistakes

| Mistake | Why it's wrong | Do this instead |
|---|---|---|
| "The model learns from my chats" | Using a model doesn't change it; each call starts fresh | Send what it needs in the prompt (RAG, history) |
| Trusting a confident answer | Confidence isn't correctness; it predicts likely text | Give it sources, ask it to cite them, test it (evals) |
| "It saw my whole repo, it's in VS Code" | It sees only what's in the context window | Check what actually gets sent (tracing) |
| Counting words for cost and limits | Limits and prices are in tokens | ~¾ word per token; code costs more |
| Putting the API key in the code | Anyone who sees the code can spend your money | `.env` file, never committed |

## Check yourself

1. In one sentence, what does an LLM do?
2. What is a token, and what three things are measured in tokens?
3. What is the context window? Is your codebase in it?
4. Why does `1_stateless.py` forget your name, but `2_stm_ram.py` doesn't?
5. What are the only two places an LLM's knowledge comes from?
6. What is a hallucination, and why does it happen?

<details>
<summary>Answers</summary>

1. Given some text, it guesses the next piece (token), adds it, and repeats until the answer is done.
2. A small piece of text, about ¾ of an English word. Price, size limits (the context window)
   and speed are all measured in tokens.
3. Everything the LLM reads in one call: the system rules, the messages, any documents you
   added. Your codebase is **not** in it unless your app puts (parts of) it there. That's RAG.
4. The model forgets everything between calls in both. `2_stm_ram.py` **re-sends the whole
   chat** on every call, so your name is in the context window again.
5. Its training data (up to a cutoff date) and the context window of the current call.
6. A confident answer that isn't true. It happens because the model always produces likely
   text, even when it doesn't have the facts.

</details>

---

[← Learning path](README.md) · [Next: The big map →](02-the-big-map.md)
