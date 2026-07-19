"""
02 - Building a Richer Knowledge Graph
=======================================
Real systems don't have one or two triples -- they have thousands, built
from structured sources (CSVs, databases, sensor feeds). This module shows
the common pattern: iterate over rows of "plain" data and emit triples,
which is exactly how a CSV-to-knowledge-graph ETL pipeline works in
production (see project 2, lng-plant-ontology-kg, for the applied version).

Run:
    python src/s02_building_graphs.py
"""
from rdflib import Graph, Namespace, Literal, RDF, RDFS, XSD

from _common import banner, DATA_DIR

EX = Namespace("https://example.org/plant#")

# "Plain" tabular data you might pull from a CSV export or a SCADA
# historian. Nothing here is semantic yet -- it's just rows.
EQUIPMENT_ROWS = [
    {"id": "Pump201", "type": "Pump", "train": "Train1", "power_kw": 450},
    {"id": "Pump202", "type": "Pump", "train": "Train1", "power_kw": 450},
    {"id": "HeatExchanger301", "type": "HeatExchanger", "train": "Train1", "power_kw": 0},
    {"id": "Compressor101", "type": "Compressor", "train": "Train1", "power_kw": 3200},
    {"id": "Compressor102", "type": "Compressor", "train": "Train2", "power_kw": 3200},
]


def rows_to_graph(rows: list[dict]) -> Graph:
    """The core ETL step: map each tabular row onto RDF triples."""
    g = Graph()
    g.bind("ex", EX)

    for row in rows:
        subject = EX[row["id"]]
        g.add((subject, RDF.type, EX[row["type"]]))
        g.add((subject, RDFS.label, Literal(row["id"])))
        g.add((subject, EX.locatedIn, EX[row["train"]]))
        g.add((subject, EX.ratedPowerKW, Literal(row["power_kw"], datatype=XSD.integer)))
        g.add((EX[row["train"]], RDF.type, EX.ProcessTrain))

    return g


def main() -> None:
    banner("Building a knowledge graph from tabular data")
    g = rows_to_graph(EQUIPMENT_ROWS)
    print(f"Generated {len(g)} triples from {len(EQUIPMENT_ROWS)} equipment rows.\n")

    out_path = DATA_DIR / "equipment_graph.ttl"
    g.serialize(destination=str(out_path), format="turtle")
    print(f"Wrote graph to {out_path}")
    print("\nPreview:\n")
    print(g.serialize(format="turtle"))


if __name__ == "__main__":
    main()
