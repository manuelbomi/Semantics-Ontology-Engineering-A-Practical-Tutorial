from s02_building_graphs import rows_to_graph, EQUIPMENT_ROWS
from s08_llm_ontology_grounding import translate_question, answer_question


def test_translate_power_threshold_question():
    intent, sparql = translate_question("equipment above 1000 kw")
    assert intent == "power_threshold"
    assert "1000" in sparql


def test_translate_train_question():
    intent, sparql = translate_question("what is in train 1")
    assert intent == "in_train"
    assert "Train1" in sparql


def test_answer_is_grounded_in_graph_facts():
    g = rows_to_graph(EQUIPMENT_ROWS)
    answer = answer_question(g, "Which equipment has rated power above 1000 kW?")
    assert "Compressor101" in answer
    assert "Pump201" not in answer


def test_answer_reports_no_match_instead_of_guessing():
    g = rows_to_graph(EQUIPMENT_ROWS)
    answer = answer_question(g, "equipment above 999999 kw")
    assert "no equipment" in answer.lower()
