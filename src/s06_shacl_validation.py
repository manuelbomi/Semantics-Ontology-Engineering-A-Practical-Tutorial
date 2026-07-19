"""
06 - Data Quality with SHACL
=============================
OWL answers "what can be inferred?". SHACL (Shapes Constraint Language)
answers a different, equally important question: "is this data actually
valid?" SHACL shapes express constraints (required properties, value
ranges, cardinalities) and a validator reports violations -- this is the
semantic-web equivalent of a JSON Schema validator, and it's how you keep
a knowledge graph trustworthy as more teams contribute data to it.

Run:
    python src/s06_shacl_validation.py
"""
from rdflib import Graph, Namespace, Literal, RDF, XSD
from pyshacl import validate

from _common import banner

EX = Namespace("https://example.org/plant#")
SH = Namespace("http://www.w3.org/ns/shacl#")

SHAPES_TTL = """
@prefix ex: <https://example.org/plant#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:CompressorShape
    a sh:NodeShape ;
    sh:targetClass ex:Compressor ;
    sh:property [
        sh:path ex:ratedPowerKW ;
        sh:datatype xsd:integer ;
        sh:minInclusive 0 ;
        sh:maxInclusive 10000 ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
    ] ;
    sh:property [
        sh:path ex:locatedIn ;
        sh:class ex:ProcessTrain ;
        sh:minCount 1 ;
    ] .
"""


def build_data_graph(*, inject_bad_record: bool) -> Graph:
    g = Graph()
    g.bind("ex", EX)

    g.add((EX.Compressor101, RDF.type, EX.Compressor))
    g.add((EX.Compressor101, EX.ratedPowerKW, Literal(3200, datatype=XSD.integer)))
    g.add((EX.Compressor101, EX.locatedIn, EX.Train1))
    g.add((EX.Train1, RDF.type, EX.ProcessTrain))

    if inject_bad_record:
        # Missing ratedPowerKW entirely, and locatedIn points at something
        # that is not a ProcessTrain -- both should trip the shape.
        g.add((EX.Compressor999, RDF.type, EX.Compressor))
        g.add((EX.Compressor999, EX.locatedIn, EX.NotATrain))

    return g


def main() -> None:
    banner("SHACL validation: is the data actually valid?")
    shapes_graph = Graph().parse(data=SHAPES_TTL, format="turtle")

    print("Case 1: clean data\n")
    conforms, _, report_text = validate(
        build_data_graph(inject_bad_record=False),
        shacl_graph=shapes_graph,
    )
    print(f"  Conforms: {conforms}")

    print("\nCase 2: data with a malformed Compressor999 record\n")
    conforms, _, report_text = validate(
        build_data_graph(inject_bad_record=True),
        shacl_graph=shapes_graph,
    )
    print(f"  Conforms: {conforms}\n")
    print(report_text)


if __name__ == "__main__":
    main()
