"""
05 - Reasoning and Inference
=============================
The payoff of formal semantics: a reasoner can derive facts that were
never explicitly stated, purely from the ontology's logic. Here we assert
that Compressor is a subclass of RotatingEquipment, and that
RotatingEquipment is a subclass of Equipment. A reasoner then infers that
every Compressor individual is also Equipment, without anyone writing that
triple by hand.

We use owlrl (OWL 2 RL profile), a lightweight forward-chaining reasoner
that works directly on rdflib graphs -- no external server required.

Run:
    python src/s05_reasoning_inference.py
"""
from rdflib import Graph, Namespace, RDF, RDFS
from owlrl import DeductiveClosure, OWLRL_Semantics

from _common import banner

EX = Namespace("https://example.org/plant#")


def build_asserted_graph() -> Graph:
    g = Graph()
    g.bind("ex", EX)

    # Class hierarchy (T-Box): the ontology's logic.
    g.add((EX.Compressor, RDFS.subClassOf, EX.RotatingEquipment))
    g.add((EX.RotatingEquipment, RDFS.subClassOf, EX.Equipment))
    g.add((EX.Equipment, RDFS.subClassOf, EX.Asset))

    # Facts (A-Box): only the most specific type is asserted.
    g.add((EX.Compressor101, RDF.type, EX.Compressor))
    g.add((EX.Compressor102, RDF.type, EX.Compressor))

    return g


def main() -> None:
    banner("Reasoning: deriving implicit facts from ontology logic")
    g = build_asserted_graph()

    print(f"Before reasoning: {len(g)} asserted triples.")
    print("Types explicitly known for Compressor101:")
    for _, _, t in g.triples((EX.Compressor101, RDF.type, None)):
        print(f"  {g.namespace_manager.normalizeUri(t)}")

    # Materialize the deductive closure: apply RDFS/OWL entailment rules
    # until no new triples can be derived.
    DeductiveClosure(OWLRL_Semantics).expand(g)

    print(f"\nAfter reasoning: {len(g)} triples (asserted + inferred).")
    print("Types now known for Compressor101 (inferred via subClassOf chain):")
    for _, _, t in sorted(g.triples((EX.Compressor101, RDF.type, None))):
        print(f"  {g.namespace_manager.normalizeUri(t)}")

    print(
        "\nNotice ex:Equipment and ex:Asset appear even though we only ever "
        "asserted 'Compressor101 is a Compressor'. The reasoner walked the "
        "subClassOf chain for us -- this is what lets downstream queries "
        "(e.g. 'find all Assets') stay correct as the ontology grows."
    )


if __name__ == "__main__":
    main()
