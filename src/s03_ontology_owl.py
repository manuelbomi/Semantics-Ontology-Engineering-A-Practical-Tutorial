"""
03 - Ontology Engineering with OWL
===================================
RDF gives you facts. OWL (Web Ontology Language) gives you a *schema* for
those facts: class hierarchies, property domains/ranges, cardinality
restrictions, and disjointness -- the vocabulary an ontology is built from.

This module defines a small industrial-equipment ontology with owlready2,
which lets us write the ontology in Python and get a real .owl file out.

Run:
    python src/s03_ontology_owl.py
"""
from owlready2 import (
    get_ontology,
    Thing,
    ObjectProperty,
    DataProperty,
    FunctionalProperty,
    AllDisjoint,
)

from _common import banner, DATA_DIR

ONTO_IRI = "https://example.org/onto/plant-equipment.owl"


def build_ontology():
    onto = get_ontology(ONTO_IRI)

    with onto:
        # --- Class hierarchy ---
        class Equipment(Thing):
            """Top-level class for any piece of physical plant equipment."""

        class RotatingEquipment(Equipment):
            """Equipment with moving/rotating parts (compressors, pumps)."""

        class StaticEquipment(Equipment):
            """Equipment with no moving parts (tanks, heat exchangers)."""

        class Compressor(RotatingEquipment):
            pass

        class Pump(RotatingEquipment):
            pass

        class HeatExchanger(StaticEquipment):
            pass

        class StorageTank(StaticEquipment):
            pass

        class ProcessTrain(Thing):
            """A logical grouping of equipment that together perform one
            liquefaction/process function."""

        # Rotating and static equipment can never be the same individual --
        # a reasoner can use this to flag inconsistent data.
        AllDisjoint([RotatingEquipment, StaticEquipment])

        # --- Object properties (relationships between individuals) ---
        class locatedIn(ObjectProperty, FunctionalProperty):
            """Every piece of equipment is located in exactly one train."""
            domain = [Equipment]
            range = [ProcessTrain]

        class hasFailureMode(ObjectProperty):
            domain = [Equipment]

        # --- Data properties (relationships to literal values) ---
        class ratedPowerKW(DataProperty, FunctionalProperty):
            domain = [Equipment]
            range = [float]

        class FailureMode(Thing):
            pass

    return onto


def main() -> None:
    banner("Ontology engineering with OWL (owlready2)")
    onto = build_ontology()

    out_path = DATA_DIR / "plant_equipment_ontology.owl"
    onto.save(file=str(out_path), format="rdfxml")
    print(f"Saved ontology to {out_path}\n")

    print("Class hierarchy:")
    for cls in onto.classes():
        parents = [p.name for p in cls.is_a if hasattr(p, "name")]
        print(f"  {cls.name:<18} subClassOf {parents}")

    print("\nObject/data properties:")
    for prop in list(onto.object_properties()) + list(onto.data_properties()):
        domain = [d.name for d in prop.domain]
        rng = [getattr(r, "name", str(r)) for r in prop.range]
        print(f"  {prop.name:<15} domain={domain} range={rng}")

    # Instantiate one individual to show classes are usable, not just declared.
    Compressor101 = onto.Compressor("Compressor101")
    Train1 = onto.ProcessTrain("Train1")
    Compressor101.locatedIn = Train1
    Compressor101.ratedPowerKW = 3200.0

    print(f"\nIndividual: {Compressor101.name}")
    print(f"  is a: {[c.name for c in Compressor101.is_a]}")
    print(f"  locatedIn: {Compressor101.locatedIn.name}")
    print(f"  ratedPowerKW: {Compressor101.ratedPowerKW}")


if __name__ == "__main__":
    main()
