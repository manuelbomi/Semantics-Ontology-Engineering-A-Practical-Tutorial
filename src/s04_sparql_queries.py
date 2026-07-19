"""
04 - Querying with SPARQL
==========================
SPARQL is to RDF what SQL is to relational tables. This module runs
SELECT, ASK, and CONSTRUCT queries against the graph built in module 02,
which is the standard way applications and agents retrieve facts from a
knowledge graph.

Run:
    python src/s04_sparql_queries.py
"""
from rdflib import Graph

from _common import banner, DATA_DIR
from s02_building_graphs import rows_to_graph, EQUIPMENT_ROWS

SELECT_HIGH_POWER = """
PREFIX ex: <https://example.org/plant#>
SELECT ?equipment ?label ?power
WHERE {
    ?equipment a ?type ;
               rdfs:label ?label ;
               ex:ratedPowerKW ?power .
    FILTER (?power > 1000)
}
ORDER BY DESC(?power)
"""

ASK_TRAIN1_HAS_COMPRESSOR = """
PREFIX ex: <https://example.org/plant#>
ASK {
    ?c a ex:Compressor ;
       ex:locatedIn ex:Train1 .
}
"""

CONSTRUCT_TRAIN_SUMMARY = """
PREFIX ex: <https://example.org/plant#>
CONSTRUCT {
    ?train ex:hasMember ?equipment .
}
WHERE {
    ?equipment ex:locatedIn ?train .
}
"""

COUNT_BY_TYPE = """
PREFIX ex: <https://example.org/plant#>
SELECT ?type (COUNT(?equipment) AS ?count)
WHERE {
    ?equipment a ?type .
    FILTER (?type != ex:ProcessTrain)
}
GROUP BY ?type
ORDER BY DESC(?count)
"""


def main() -> None:
    banner("SPARQL queries over the equipment knowledge graph")
    g: Graph = rows_to_graph(EQUIPMENT_ROWS)

    print("Q1 - SELECT: equipment rated above 1000 kW\n")
    for row in g.query(SELECT_HIGH_POWER):
        print(f"  {row.label}  ({row.power} kW)")

    print("\nQ2 - ASK: does Train1 contain a Compressor?")
    print(f"  -> {bool(g.query(ASK_TRAIN1_HAS_COMPRESSOR))}")

    print("\nQ3 - CONSTRUCT: derive ex:hasMember from the inverse ex:locatedIn")
    derived = g.query(CONSTRUCT_TRAIN_SUMMARY).graph
    for s, p, o in sorted(derived):
        print(f"  {g.namespace_manager.normalizeUri(s)} hasMember {g.namespace_manager.normalizeUri(o)}")

    print("\nQ4 - SELECT + GROUP BY: equipment count per type")
    for row in g.query(COUNT_BY_TYPE):
        # NOTE: ResultRow already defines a .count() method (it behaves like
        # a namedtuple), so the bound "?count" variable must be accessed via
        # indexing rather than attribute access to avoid shadowing it.
        type_label = g.namespace_manager.normalizeUri(row.type)
        print(f"  {type_label:<25} {row['count']}")


if __name__ == "__main__":
    main()
