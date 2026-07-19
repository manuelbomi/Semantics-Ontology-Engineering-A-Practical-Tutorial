"""
08 - Grounding an LLM Agent in the Ontology
=============================================
This is where semantics meets agentic AI. LLMs hallucinate freely when
asked about your specific plant's equipment because they have no access
to your facts. The fix is *grounding*: the agent doesn't answer from
parametric memory, it translates a question into a SPARQL query, runs it
against the knowledge graph, and answers only from the returned facts.

To keep this module runnable with zero API keys, `translate_question`
below is a small deterministic template matcher standing in for an LLM's
tool-call step. In production you would replace it with a real model
(e.g. Claude) given the ontology schema + a `run_sparql` tool -- the
`NL_TO_SPARQL_SYSTEM_PROMPT` constant is exactly the system prompt you'd
hand that model. Everything downstream (execute query, format grounded
answer) is unchanged either way, which is the point: the semantic layer
is what makes the agent's answers auditable, regardless of which model
sits on top of it.

Run:
    python src/s08_llm_ontology_grounding.py
"""
import re

from rdflib import Graph

from _common import banner
from s02_building_graphs import rows_to_graph, EQUIPMENT_ROWS

NL_TO_SPARQL_SYSTEM_PROMPT = """\
You are a data access layer for a plant knowledge graph. You never invent
facts. Given a natural-language question, emit a single SPARQL query
against the schema below, execute it with the `run_sparql` tool, and
answer using ONLY the rows it returns. If the query returns no rows, say
so explicitly -- do not guess.

Schema:
  ex:Compressor, ex:Pump, ex:HeatExchanger  rdfs:subClassOf  ex:Equipment
  ?equipment  ex:locatedIn      ?train        (?train a ex:ProcessTrain)
  ?equipment  ex:ratedPowerKW   ?power        (xsd:integer)
  ?equipment  rdfs:label        ?label
"""

# A tiny intent -> SPARQL template table. Swap this function for a real
# LLM tool-call and nothing else in the pipeline needs to change.
_TEMPLATES = {
    "power_threshold": """
        PREFIX ex: <https://example.org/plant#>
        SELECT ?label ?power WHERE {{
            ?e rdfs:label ?label ; ex:ratedPowerKW ?power .
            FILTER (?power > {threshold})
        }} ORDER BY DESC(?power)
    """,
    "in_train": """
        PREFIX ex: <https://example.org/plant#>
        SELECT ?label WHERE {{
            ?e rdfs:label ?label ; ex:locatedIn ex:{train} .
        }} ORDER BY ?label
    """,
}


def translate_question(question: str) -> tuple[str, str]:
    """Rule-based stand-in for an LLM's NL -> SPARQL tool call."""
    q = question.lower()

    m = re.search(r"(above|over|more than)\s+(\d+)\s*kw", q)
    if m:
        threshold = int(m.group(2))
        return "power_threshold", _TEMPLATES["power_threshold"].format(threshold=threshold)

    m = re.search(r"train\s*(\d+)", q)
    if m:
        train = f"Train{m.group(1)}"
        return "in_train", _TEMPLATES["in_train"].format(train=train)

    raise ValueError(f"No template matched question: {question!r}")


def run_sparql(g: Graph, query: str):
    return list(g.query(query))


def answer_question(g: Graph, question: str) -> str:
    intent, sparql = translate_question(question)
    rows = run_sparql(g, sparql)

    if not rows:
        return "I found no equipment matching that in the knowledge graph."

    if intent == "power_threshold":
        items = "; ".join(f"{r.label} ({r.power} kW)" for r in rows)
        return f"Equipment matching your power criterion: {items}."

    if intent == "in_train":
        items = ", ".join(str(r.label) for r in rows)
        return f"Equipment in that train: {items}."

    return "Unhandled intent."


def main() -> None:
    banner("Grounding an agent's answers in the knowledge graph")
    g = rows_to_graph(EQUIPMENT_ROWS)

    print("System prompt an LLM-based version of this agent would use:\n")
    print(NL_TO_SPARQL_SYSTEM_PROMPT)

    questions = [
        "Which equipment has rated power above 1000 kW?",
        "What equipment is in Train 1?",
    ]
    for q in questions:
        print(f"\nQ: {q}")
        intent, sparql = translate_question(q)
        print(f"   [translated to SPARQL, intent={intent}]")
        print(f"A: {answer_question(g, q)}")


if __name__ == "__main__":
    main()
