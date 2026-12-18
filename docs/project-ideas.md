# Agent project ideas

> Ideas from the course live sessions, arranged so each one answers the same 3 questions:
> **what does the user do? what do we RAG over? what needs a tool (or MCP server)?**
> Links: [course roadmap](course-roadmap.md) (section 5, capstones) · [MCP](concepts/02-agentic-ai/05-mcp.md) · [RAG](concepts/01-rag/README.md)

## The one rule to sort everything

| Use **RAG** when the agent must… | Use a **tool / MCP server** when the agent must… |
|---|---|
| **read** knowledge stored in documents | get **live** data (prices, balances, server CPU right now) |
| the data changes **slowly** (rules, reports, manuals) | **do** something (send an email, place an order, run Terraform) |
| e.g. *"What does SEBI say about…?"* | e.g. *"What is my portfolio worth today?"* |

![Three project ideas side by side: what the user does, what to use RAG over, and which tools or MCP servers each one needs](assets/images/course/project-ideas.svg)

## Project 1: Trading and financial agent

**For:** traders and investors who want answers about stocks and markets.

| | |
|---|---|
| User does | Asks about a stock or the market; tracks their trades |
| RAG over | Company / annual reports, market news |
| Tools / MCP | Live prices (a market-data API); a broker MCP server (e.g. Zerodha) for holdings and orders |
| Watch out | Placing an order is a real action with real money: ask the human to **approve** it ([guardrails](concepts/02-agentic-ai/02-building-blocks.md)) |

## Project 2: Personal wealth advisor

**For:** anyone who wants help planning their money.

**Requirements**

1. Upload bank statements and the portfolio.
2. Ask simple investment questions, or for advice.
3. Set goals and plan long term (e.g. "retire at 55", "a house in 5 years").

**Where can we apply RAG?**

| Source | Why RAG fits | RAG work needed |
|---|---|---|
| The user's bank statements, company reports | Long PDFs; the agent needs the right few lines | Parse PDFs and tables, chunk, embed |
| RBI guidelines, tax rules, SEBI rules | Big rule books that change slowly | Chunk by section, keep the rule number in metadata |
| Mutual fund documents (fact sheets, scheme info) | Many similar documents; need the right fund | Parsing, chunking, embedding; filter by fund name |

**Tools / MCP:** a calculator (SIP, returns, inflation), calendar and email to remind the user
(e.g. through a Gmail MCP server), notifications.

> ⚠️ **Guardrail:** the notes say "5 years → 25% returns". An advisor agent must **never promise**
> a return. It can show what a goal **needs** ("to reach X in 5 years you'd need about Y% a year")
> and the risk that comes with it. Real financial advice is also regulated, so a real product
> needs a human advisor in the loop.

## Project 3: Infra SaaS for DevOps and architects

**For:** DevOps engineers and architects who design, build and run cloud systems.

**The lifecycle**

```mermaid
flowchart LR
    A["1. Design<br/>→ HLD"] --> B["2. Provision<br/>→ Terraform"] --> C["3. Operate<br/>→ logs, metrics"] --> D["4. Improve"]
    D --> A
```

| | |
|---|---|
| User does | Designs an architecture (or uploads one), provisions it, monitors it, reads logs and performance |
| RAG over | **Logs** (memory, CPU, errors), runbooks, past incidents |
| Tools / MCP | The cloud provider, git, docker, Terraform, Prometheus (metrics), Grafana (dashboards) |
| Watch out | `terraform apply` can delete real servers: plan first, human approves, then apply |

> 💡 **Logs are a special RAG case.** There are millions of lines, most are boring, and the newest
> matter most. Filter by time and service first (metadata), then search the meaning.

## MCP / skills examples from the session

| Example | What it gives the agent |
|---|---|
| Calendar | Read and create events ("remind me to review my SIP on the 1st") |
| Email (Gmail) | Read the inbox, send a summary |
| Notifications | Push an alert ("CPU above 90% on server 3") |

See [MCP vs. skills](concepts/02-agentic-ai/05-mcp.md#mcp-vs-skills-a-quick-note) for the difference.
