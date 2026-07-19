"""
01 - RDF Basics
===============
RDF (Resource Description Framework) models knowledge as a graph of
"triples": (subject, predicate, object). This module builds a tiny RDF
graph by hand so the shape of a triple is completely explicit before any
library abstractions get involved.

Run:
    python src/s01_rdf_basics.py
"""
from rdflib import Graph, Namespace, Literal, RDF, RDFS, XSD
from rdflib.namespace import FOAF

from _common import banner

# A namespace is just a URI prefix. It turns short local names
# ("Compressor101") into globally unique identifiers
# (https://example.org/plant#Compressor101), which is what lets two
# organizations talk about "the same thing" without collisions.
EX = Namespace("https://example.org/plant#")


def build_graph() -> Graph:
    g = Graph()
    g.bind("ex", EX)
    g.bind("foaf", FOAF)

    # --- Triple 1: type assertion ---
    # (ex:Compressor101, rdf:type, ex:Compressor)
    g.add((EX.Compressor101, RDF.type, EX.Compressor))

    # --- Triple 2: a human-readable label ---
    g.add((EX.Compressor101, RDFS.label, Literal("Compressor 101", lang="en")))

    # --- Triple 3: a typed literal (not just a string) ---
    g.add((EX.Compressor101, EX.ratedPowerKW, Literal(3200, datatype=XSD.integer)))

    # --- Triple 4: a relationship between two resources ---
    g.add((EX.Compressor101, EX.locatedIn, EX.Train1))
    g.add((EX.Train1, RDF.type, EX.ProcessTrain))
    g.add((EX.Train1, RDFS.label, Literal("LNG Train 1", lang="en")))

    # --- Triple 5: reusing a well-known vocabulary (FOAF) for a person ---
    g.add((EX.EngineerJDoe, RDF.type, FOAF.Person))
    g.add((EX.EngineerJDoe, FOAF.name, Literal("J. Doe")))
    g.add((EX.EngineerJDoe, EX.responsibleFor, EX.Compressor101))

    return g


def main() -> None:
    banner("RDF Basics: triples, namespaces, literals")
    g = build_graph()

    print(f"\nGraph has {len(g)} triples.\n")
    print("Every fact is a (subject, predicate, object) statement:\n")
    for s, p, o in sorted(g):
        print(f"  {s.n3(g.namespace_manager)}  {p.n3(g.namespace_manager)}  {o.n3(g.namespace_manager)}")

    print("\nSerialized as Turtle (the human-friendly RDF syntax):\n")
    print(g.serialize(format="turtle"))


if __name__ == "__main__":
    main()
