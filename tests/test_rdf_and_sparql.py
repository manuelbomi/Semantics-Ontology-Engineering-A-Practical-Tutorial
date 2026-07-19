from s01_rdf_basics import build_graph, EX
from s02_building_graphs import rows_to_graph, EQUIPMENT_ROWS
from s04_sparql_queries import SELECT_HIGH_POWER, ASK_TRAIN1_HAS_COMPRESSOR
from rdflib import RDF


def test_rdf_basics_graph_has_expected_types():
    g = build_graph()
    assert (EX.Compressor101, RDF.type, EX.Compressor) in g
    assert len(g) > 0


def test_rows_to_graph_triple_count():
    g = rows_to_graph(EQUIPMENT_ROWS)
    # 4 triples per row: type, label, locatedIn, ratedPowerKW
    # plus one ProcessTrain type triple per distinct train (2 trains).
    assert len(g) == 4 * len(EQUIPMENT_ROWS) + 2


def test_sparql_select_filters_by_power():
    g = rows_to_graph(EQUIPMENT_ROWS)
    rows = list(g.query(SELECT_HIGH_POWER))
    labels = {str(r.label) for r in rows}
    assert "Compressor101" in labels
    assert "Compressor102" in labels
    assert "Pump201" not in labels  # 450 kW, below the 1000 kW filter


def test_sparql_ask_true_for_train1_compressor():
    g = rows_to_graph(EQUIPMENT_ROWS)
    assert bool(g.query(ASK_TRAIN1_HAS_COMPRESSOR)) is True
