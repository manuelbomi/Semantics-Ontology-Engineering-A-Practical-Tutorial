#!/usr/bin/env python
"""Run every tutorial module in order, exactly like reading the README
top to bottom. Useful as a smoke test and as a single command for a
reviewer to see the whole tutorial execute.

Usage:
    python run_all.py
"""
import runpy
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC))

MODULES = [
    "s01_rdf_basics",
    "s02_building_graphs",
    "s03_ontology_owl",
    "s04_sparql_queries",
    "s05_reasoning_inference",
    "s06_shacl_validation",
    "s07_knowledge_graph_pipeline",
    "s08_llm_ontology_grounding",
]

if __name__ == "__main__":
    for name in MODULES:
        runpy.run_module(name, run_name="__main__")
    print("\nAll tutorial modules ran successfully.")
