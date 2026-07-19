"""
07 - End-to-End Knowledge Graph Pipeline
==========================================
This ties modules 01-06 together into one pipeline: ingest raw records,
map them onto the ontology, validate with SHACL, run a reasoner, then
query. This is the same shape as the applied pipelines in
lng-plant-ontology-kg and manufacturing-semantic-digital-twin, just with
toy data.

Run:
    python src/s07_knowledge_graph_pipeline.py
"""
from rdflib import Graph, RDF, RDFS
from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate

from _common import banner
from s02_building_graphs import rows_to_graph, EQUIPMENT_ROWS, EX

ONTOLOGY_AXIOMS = """
@prefix ex: <https://example.org/plant#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

ex:Compressor rdfs:subClassOf ex:RotatingEquipment .
ex:Pump rdfs:subClassOf ex:RotatingEquipment .
ex:HeatExchanger rdfs:subClassOf ex:StaticEquipment .
ex:RotatingEquipment rdfs:subClassOf ex:Equipment .
ex:StaticEquipment rdfs:subClassOf ex:Equipment .
"""

SHAPES_TTL = """
@prefix ex: <https://example.org/plant#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:EquipmentShape
    a sh:NodeShape ;
    sh:targetClass ex:Equipment ;
    sh:property [
        sh:path ex:locatedIn ;
        sh:minCount 1 ;
    ] .
"""

FIND_ROTATING_EQUIPMENT = """
PREFIX ex: <https://example.org/plant#>
SELECT ?equipment ?label
WHERE {
    ?equipment a ex:RotatingEquipment ;
               rdfs:label ?label .
}
ORDER BY ?label
"""


def run_pipeline() -> Graph:
    # Step 1: ingest raw tabular data -> RDF (module 02's ETL step).
    data_graph = rows_to_graph(EQUIPMENT_ROWS)
    print(f"Step 1 - Ingested {len(EQUIPMENT_ROWS)} rows -> {len(data_graph)} triples.")

    # Step 2: merge in the ontology's class axioms.
    data_graph += Graph().parse(data=ONTOLOGY_AXIOMS, format="turtle")
    print(f"Step 2 - Merged ontology axioms -> {len(data_graph)} triples.")

    # Step 3: validate against SHACL shapes before trusting the data.
    shapes_graph = Graph().parse(data=SHAPES_TTL, format="turtle")
    conforms, _, report = validate(data_graph, shacl_graph=shapes_graph)
    print(f"Step 3 - SHACL validation conforms: {conforms}")
    if not conforms:
        raise ValueError(f"Data failed validation, aborting pipeline:\n{report}")

    # Step 4: reason over the graph so ex:RotatingEquipment membership
    # becomes queryable even though it was never asserted directly.
    DeductiveClosure(OWLRL_Semantics).expand(data_graph)
    print(f"Step 4 - Reasoning complete -> {len(data_graph)} triples.")

    return data_graph


def main() -> None:
    banner("End-to-end pipeline: ingest -> validate -> reason -> query")
    g = run_pipeline()

    print("\nStep 5 - Query: which equipment is RotatingEquipment "
          "(a class no row explicitly mentioned)?\n")
    for row in g.query(FIND_ROTATING_EQUIPMENT):
        print(f"  {row.label}")


if __name__ == "__main__":
    main()
