"""
2_graphrag_neo4j.py: the same Graph RAG as 1_graphrag.py, but the graph is stored in Neo4j, a
real graph database, instead of in memory. Extraction, entity matching and the QnA agent are
reused from 1_graphrag.py; only STORE and RETRIEVE change (they become Cypher queries).

Why a graph database: the graph survives restarts, can grow to millions of nodes, can be
explored visually in the Neo4j Browser, and can be queried with Cypher.

Needs a running Neo4j (e.g. Neo4j Desktop, or Docker:
    docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/your-password neo4j:5)
and in .env: OPENAI_API_KEY, NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD.

Run from the repo root:
    uv run modules/05-graphrag/2_graphrag_neo4j.py
    uv run modules/05-graphrag/2_graphrag_neo4j.py --depth 1

Commands at "You:": a question, "clear" (delete the graph), or exit.
Explore the graph at http://localhost:7474 with:  MATCH (a)-[r]->(b) RETURN a, r, b LIMIT 100
"""

import argparse
import importlib.util
import os
import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from neo4j import GraphDatabase

HERE = Path(__file__).resolve().parent

# "1_graphrag.py" starts with a digit, so it can't be imported normally. Load it by path to reuse
# its schemas, prompts, extraction and QnA agent (the same pipeline, only storage differs).
_spec = importlib.util.spec_from_file_location("graphrag", HERE / "1_graphrag.py")
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")


def to_rel_type(predicate: str) -> str:
    """Cypher can't take a relationship TYPE as a query parameter, so it goes into the query
    text. Allow only A-Z, 0-9 and _ so an LLM-written predicate can't inject Cypher."""
    rel = re.sub(r"[^A-Z0-9_]+", "_", predicate.upper()).strip("_")
    return rel or "RELATED_TO"


# ---------------------------------------------------------------------------
# 3. STORE in Neo4j
# ---------------------------------------------------------------------------


def build_graph(driver, relationships) -> None:
    driver.execute_query("CREATE CONSTRAINT IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE")
    clear_graph(driver)  # rebuild from scratch on every run
    for r in relationships:
        subject, obj = r.subject.strip(), r.obj.strip()
        if not subject or not obj:
            continue
        # MERGE = "create if it doesn't exist yet", so repeated facts don't duplicate nodes
        driver.execute_query(
            f"MERGE (a:Entity {{name: $subject}}) "
            f"MERGE (b:Entity {{name: $obj}}) "
            f"MERGE (a)-[:{to_rel_type(r.predicate)}]->(b)",
            subject=subject, obj=obj,
        )


def clear_graph(driver) -> None:
    driver.execute_query("MATCH (e:Entity) DETACH DELETE e")


def graph_stats(driver) -> tuple[int, int]:
    nodes, _, _ = driver.execute_query("MATCH (e:Entity) RETURN count(e) AS c")
    rels, _, _ = driver.execute_query("MATCH (:Entity)-[r]->(:Entity) RETURN count(r) AS c")
    return nodes[0]["c"], rels[0]["c"]


# ---------------------------------------------------------------------------
# 4. RETRIEVE with Cypher
# ---------------------------------------------------------------------------


def match_nodes(driver, name: str) -> list[str]:
    needle = name.strip().lower()
    if len(needle) < g.MIN_NAME_LEN:
        return []
    exact, _, _ = driver.execute_query(
        "MATCH (e:Entity) WHERE toLower(e.name) = $needle RETURN e.name AS name", needle=needle)
    if exact:
        return [r["name"] for r in exact]
    partial, _, _ = driver.execute_query(
        "MATCH (e:Entity) WHERE toLower(e.name) CONTAINS $needle RETURN e.name AS name", needle=needle)
    return [r["name"] for r in partial]


def graph_retrieve(driver, entity_extractor, question: str, depth: int):
    result = entity_extractor.invoke({"messages": [{"role": "user", "content": question}]})
    names = result["structured_response"].names

    facts = set()
    for name in names:
        for node in match_nodes(driver, name):
            # Variable-length path: 1 to `depth` hops, in either direction. The hop count can't be
            # a parameter in Cypher, so it's written into the query (it's a validated int).
            records, _, _ = driver.execute_query(
                f"MATCH path = (start:Entity {{name: $name}})-[*1..{int(depth)}]-(:Entity) "
                "UNWIND relationships(path) AS rel "
                "RETURN DISTINCT startNode(rel).name AS source, type(rel) AS relation, endNode(rel).name AS target",
                name=node,
            )
            for rec in records:
                facts.add(f"{rec['source']} -[{rec['relation']}]-> {rec['target']}")

    facts = sorted(facts)[:g.MAX_FACTS]
    if not facts:
        return names, "No relevant graph data found."
    return names, "Knowledge graph facts:\n" + "\n".join(facts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=str(HERE.parents[1] / "sample_data" / "sample_project"))
    parser.add_argument("--depth", type=int, default=g.DEPTH, help="how many hops to walk from each matched node")
    args = parser.parse_args()

    llm = ChatOpenAI(model=g.MODEL, temperature=0)
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
    try:
        driver.verify_connectivity()

        files = g.load_codebase(str(Path(args.repo).resolve()))                       # step 1: LOAD
        print(f"Loaded {len(files)} files. Extracting relationships (one LLM call per file)…")
        relationships = g.extract_relationships(g.build_extractor(llm), files)          # step 2: EXTRACT
        build_graph(driver, relationships)                                             # step 3: STORE
        nodes, rels = graph_stats(driver)
        print(f"Neo4j graph: {nodes} nodes, {rels} relationships  (browse: http://localhost:7474)")

        entity_extractor = create_agent(llm, tools=[], response_format=g.Entities, system_prompt=g.ENTITY_PROMPT)
        qa_agent = g.build_qa_agent(llm)

        print("Ready. Ask your question. Type 'clear' to delete the graph, 'exit' to quit")
        while True:
            question = input("\nYou: ").strip()
            if not question or question.lower() in ("exit", "quit"):
                break
            if question.lower() == "clear":
                if input("Delete the whole graph? (yes/no): ").strip().lower() == "yes":
                    clear_graph(driver)
                    print("Graph deleted.")
                continue

            names, context = graph_retrieve(driver, entity_extractor, question, args.depth)  # step 4
            print(f"  🔍 entities {names} → {context.count(chr(10))} facts")
            result = qa_agent.invoke(                                                        # step 5
                {"messages": [{"role": "user", "content": f"{context}\n\nQuestion: {question}"}]}
            )
            print(f"Agent: {result['messages'][-1].content}")
    finally:
        driver.close()
