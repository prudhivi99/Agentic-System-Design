"""
1_graphrag.py: Graph RAG over a codebase. An LLM reads each file and extracts relationships
(e.g. "TaskService -CALLS-> AuthService.get_current_user"). They become a graph (NetworkX, in
memory). To answer a question, we find the code names it mentions, walk the graph around them,
and give those relationships to the LLM as context.

Why: vector and keyword search find chunks that LOOK like the question. They can't follow
connections ("what calls this?", "what happens after that?"). A graph stores the connections.

Run from the repo root (needs OPENAI_API_KEY in .env):
    uv run modules/05-graphrag/1_graphrag.py                 # sample_project, 2 hops
    uv run modules/05-graphrag/1_graphrag.py --depth 1       # only direct neighbours
    uv run modules/05-graphrag/1_graphrag.py --repo /path/to/repo

Building the graph makes one LLM call per file (13 for sample_project), so startup takes a
little while. Type a question at "You:". Type exit to quit.
"""

import argparse
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

import networkx as nx
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

MODEL = "gpt-4o-mini"
DEPTH = 2            # how many hops to walk from each matched node
MIN_NAME_LEN = 3     # ignore very short entity names: "a" would match almost every node
MAX_FACTS = 150      # cap the context so a huge neighbourhood can't flood the prompt


# ---------------------------------------------------------------------------
# Structured output schemas. The LLM must fill these in, so we get typed Python objects
# back instead of free text we would have to parse.
# ---------------------------------------------------------------------------


class Relationship(BaseModel):
    """One fact: subject -[predicate]-> obj."""

    subject: str = Field(description="A class, function, method, constant or file, e.g. 'TaskService' or 'billing.py'")
    predicate: str = Field(description="Relationship type in UPPER_SNAKE_CASE, e.g. DEFINES, IMPORTS, CALLS, USES, INHERITS_FROM, RAISES")
    obj: str = Field(description="The target of the relationship, named the same way as subject")


class GraphDocument(BaseModel):
    relationships: list[Relationship] = Field(description="All code relationships found in this file")


class Entities(BaseModel):
    names: list[str] = Field(description="Code names mentioned in the question: classes, functions, methods, constants, files")


EXTRACT_PROMPT = (
    "Extract code relationships from the source file as (subject, predicate, object) facts. "
    "Use predicates such as DEFINES, IMPORTS, CALLS, USES, DEPENDS_ON, INHERITS_FROM, RAISES, "
    "CHECKS, SENDS_TO. Capture imports, constructor dependencies, method calls and cross-module "
    "relationships. Name things consistently: 'ClassName' for classes, 'ClassName.method' for "
    "methods, 'function_name' for functions, 'file.py' for files."
)

ENTITY_PROMPT = (
    "Extract the code-related names from the user's question: class names, function or method "
    "names, constants and file names. Return an empty list if there are none."
)

QA_PROMPT = (
    "You are a codebase assistant. Answer ONLY from the knowledge-graph facts in the user "
    "message. Reference specific classes, methods and files. If the facts don't contain the "
    "answer, say 'I could not find that in the codebase graph'."
)


# ---------------------------------------------------------------------------
# 1. LOAD: whole files (no chunking: the LLM reads each file once to extract relationships)
# ---------------------------------------------------------------------------


def load_codebase(repo_path: str) -> list[tuple[str, str]]:
    root = Path(repo_path)
    return [
        (str(path.relative_to(root)), path.read_text(encoding="utf-8", errors="ignore"))
        for path in sorted(root.rglob("*.py"))
    ]


# ---------------------------------------------------------------------------
# 2. EXTRACT: one LLM call per file, structured output → list[Relationship]
# ---------------------------------------------------------------------------


def build_extractor(llm):
    return create_agent(llm, tools=[], response_format=GraphDocument, system_prompt=EXTRACT_PROMPT)


def extract_relationships(extractor, files: list[tuple[str, str]]) -> list[Relationship]:
    relationships = []
    for i, (path, text) in enumerate(files, 1):
        result = extractor.invoke({"messages": [{"role": "user", "content": f"File: {path}\n\n{text}"}]})
        found = result["structured_response"].relationships
        relationships.extend(found)
        print(f"  [{i}/{len(files)}] {path}: {len(found)} relationships")
    return relationships


# ---------------------------------------------------------------------------
# 3. STORE: build the graph. MultiDiGraph keeps EVERY relationship between two nodes
# (a plain DiGraph would keep only the last one, e.g. CALLS would overwrite IMPORTS).
# ---------------------------------------------------------------------------


def build_graph(relationships: list[Relationship]) -> nx.MultiDiGraph:
    graph = nx.MultiDiGraph()
    for r in relationships:
        subject, obj, predicate = r.subject.strip(), r.obj.strip(), r.predicate.strip().upper()
        if subject and obj and predicate:
            graph.add_edge(subject, obj, relation=predicate)
    return graph


# ---------------------------------------------------------------------------
# 4. RETRIEVE: question → entity names → matching nodes → walk `depth` hops → facts
# ---------------------------------------------------------------------------


def match_nodes(graph: nx.MultiDiGraph, name: str) -> list[str]:
    """Find graph nodes for a name from the question. Exact (case-insensitive) matches win;
    otherwise nodes that CONTAIN the name ('get_current_user' → 'AuthService.get_current_user')."""
    needle = name.strip().lower()
    if len(needle) < MIN_NAME_LEN:
        return []
    exact = [n for n in graph.nodes if n.lower() == needle]
    return exact or [n for n in graph.nodes if needle in n.lower()]


def graph_retrieve(graph: nx.MultiDiGraph, entity_extractor, question: str, depth: int = DEPTH):
    result = entity_extractor.invoke({"messages": [{"role": "user", "content": question}]})
    names = result["structured_response"].names

    facts = set()
    for name in names:
        for node in match_nodes(graph, name):
            # ego_graph = the node plus everything within `depth` hops, ignoring arrow direction
            neighbourhood = nx.ego_graph(graph, node, radius=depth, undirected=True)
            for source, target, data in neighbourhood.edges(data=True):
                facts.add(f"{source} -[{data['relation']}]-> {target}")

    facts = sorted(facts)[:MAX_FACTS]
    if not facts:
        return names, "No relevant graph data found."
    return names, "Knowledge graph facts:\n" + "\n".join(facts)


# ---------------------------------------------------------------------------
# 5. ANSWER: a plain QnA agent that reads the facts
# ---------------------------------------------------------------------------


def build_qa_agent(llm):
    return create_agent(llm, tools=[], system_prompt=QA_PROMPT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=str(Path(__file__).resolve().parents[2] / "sample_data" / "sample_project"))
    parser.add_argument("--depth", type=int, default=DEPTH, help="how many hops to walk from each matched node")
    args = parser.parse_args()

    llm = ChatOpenAI(model=MODEL, temperature=0)

    files = load_codebase(str(Path(args.repo).resolve()))                            # step 1: LOAD
    print(f"Loaded {len(files)} files. Extracting relationships (one LLM call per file)…")
    relationships = extract_relationships(build_extractor(llm), files)               # step 2: EXTRACT
    graph = build_graph(relationships)                                               # step 3: STORE
    print(f"Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} relationships")

    entity_extractor = create_agent(llm, tools=[], response_format=Entities, system_prompt=ENTITY_PROMPT)
    qa_agent = build_qa_agent(llm)

    print("Ready. Ask your question. Type 'exit' to quit")
    while True:
        question = input("\nYou: ").strip()
        if not question or question.lower() in ("exit", "quit"):
            break

        names, context = graph_retrieve(graph, entity_extractor, question, args.depth)  # step 4: RETRIEVE
        print(f"  🔍 entities {names} → {context.count(chr(10))} facts")

        result = qa_agent.invoke(                                                      # step 5: ANSWER
            {"messages": [{"role": "user", "content": f"{context}\n\nQuestion: {question}"}]}
        )
        print(f"Agent: {result['messages'][-1].content}")
