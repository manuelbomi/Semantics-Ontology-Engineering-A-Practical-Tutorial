from rdflib import RDF

from s05_reasoning_inference import build_asserted_graph, EX
from owlrl import DeductiveClosure, OWLRL_Semantics
from s06_shacl_validation import build_data_graph
from pyshacl import validate


def test_reasoner_infers_superclass_membership():
    g = build_asserted_graph()
    assert (EX.Compressor101, RDF.type, EX.Equipment) not in g

    DeductiveClosure(OWLRL_Semantics).expand(g)

    assert (EX.Compressor101, RDF.type, EX.RotatingEquipment) in g
    assert (EX.Compressor101, RDF.type, EX.Equipment) in g
    assert (EX.Compressor101, RDF.type, EX.Asset) in g


def test_shacl_accepts_clean_data():
    from s06_shacl_validation import SHAPES_TTL
    from rdflib import Graph

    shapes = Graph().parse(data=SHAPES_TTL, format="turtle")
    conforms, _, _ = validate(build_data_graph(inject_bad_record=False), shacl_graph=shapes)
    assert conforms is True


def test_shacl_rejects_malformed_data():
    from s06_shacl_validation import SHAPES_TTL
    from rdflib import Graph

    shapes = Graph().parse(data=SHAPES_TTL, format="turtle")
    conforms, _, _ = validate(build_data_graph(inject_bad_record=True), shacl_graph=shapes)
    assert conforms is False
