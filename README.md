# Semantics & Ontology Engineering: A Practical Tutorial

A hands-on, code-first tour of the semantic web stack — **RDF, OWL,
SPARQL, SHACL, and reasoning** — ending with the part most tutorials skip:
how these tools **ground LLM-based agents** so they answer from facts
instead of guesses.

> [!NOTE]
> RDF: Resource Description Framework
> 
> OWL: Web Ontology Language
> 
> SPARQL: SPARQL Protocol and RDF Query Language
> 
> SHACL: Shapes Constraint Language

This is project 1 of a 3-part portfolio. The other two apply these exact
techniques to real industrial domains:

- [`lng-plant-ontology-kg`](../lng-plant-ontology-kg) — an ontology + knowledge graph for LNG plant predictive maintenance
- [`manufacturing-semantic-digital-twin`](../manufacturing-semantic-digital-twin) — a streaming, SOSA/SSN-aligned semantic digital twin for manufacturing equipment

---

## Why semantics and ontology matter for AI systems

LLMs are fluent but ungrounded — ask one about *your* equipment, *your*
failure history, or *your* org chart and it will confidently make
something up. An **ontology** is a formal, machine-readable model of a
domain's concepts and relationships; a **knowledge graph** is the
populated instance of that model. Together they give an AI system:

- **A shared vocabulary** — "Compressor," "locatedIn," "FailureMode" mean one precise thing across every team and every system that touches the graph.
- **Inference** — a reasoner derives new true facts from existing ones (e.g., "every Compressor is Equipment") without anyone writing that triple by hand.
- **Validation** — SHACL shapes catch bad data before it corrupts downstream decisions. The Shapes Constraint Language (SHACL) is a widely-supported W3C standard that lets us describe conditions that a dataset must meet. As with RDFS schemas and OWL ontologies, SHACL contains metadata about datasets, but this metadata serves a different purpose: to help validate the data instead of enabling inferencing.
- **Groundable answers** — an agent can translate a question into a query, run it, and answer *only* from what comes back — which is what makes its output auditable.

```mermaid
flowchart LR
    A[Raw data<br/>CSV / sensors / DB] -->|ETL mapping| B[RDF triples]
    B --> C[(Knowledge Graph)]
    D[OWL Ontology<br/>classes, properties, axioms] -.defines schema for.-> C
    E[SHACL Shapes] -.validates.-> C
    C -->|reasoning| F[Inferred facts]
    C -->|SPARQL query| G[LLM / Agent]
    G -->|grounded answer| H[User]

    style C fill:#4c6ef5,color:#fff
    style D fill:#5c7cfa,color:#fff
    style E fill:#5c7cfa,color:#fff
    style G fill:#12b886,color:#fff
```

---

## Table of contents

1. [RDF basics](#01--rdf-basics) — triples, namespaces, literals
2. [Building a knowledge graph](#02--building-a-knowledge-graph) — ETL from tabular data
3. [Ontology engineering with OWL](#03--ontology-engineering-with-owl) — classes, properties, restrictions
4. [Querying with SPARQL](#04--querying-with-sparql) — SELECT, ASK, CONSTRUCT
5. [Reasoning and inference](#05--reasoning-and-inference) — deriving implicit facts
6. [Data quality with SHACL](#06--data-quality-with-shacl) — validating graph data
7. [End-to-end pipeline](#07--end-to-end-pipeline) — ingest → validate → reason → query
8. [Grounding an LLM agent](#08--grounding-an-llm-agent) — semantics for agentic AI
9. [Getting started](#getting-started)
10. [Project structure](#project-structure)

---

## 01 · RDF basics

RDF models everything as a **triple**: `(subject, predicate, object)`.
That's the entire data model — no tables, no schema-first columns, just
statements that can be merged from any source into one graph.

```mermaid
graph LR
    S["ex:Compressor101"] -->|"rdf:type"| O1["ex:Compressor"]
    S -->|"rdfs:label"| O2["'Compressor 101'@en"]
    S -->|"ex:ratedPowerKW"| O3["3200 (xsd:integer)"]
    S -->|"ex:locatedIn"| O4["ex:Train1"]
    O4 -->|"rdf:type"| O5["ex:ProcessTrain"]
```

Run it: [`src/s01_rdf_basics.py`](src/s01_rdf_basics.py)

## 02 · Building a knowledge graph

Production knowledge graphs are built by mapping structured records
(CSV rows, database tables, API responses) onto triples — the same
pattern used later in the LNG and manufacturing projects.

Run it: [`src/s02_building_graphs.py`](src/s02_building_graphs.py)

## 03 · Ontology engineering with OWL

OWL adds a **schema layer** on top of RDF: class hierarchies, property
domains/ranges, cardinality, and disjointness constraints.

```mermaid
classDiagram
    class Equipment
    class RotatingEquipment
    class StaticEquipment
    class Compressor
    class Pump
    class HeatExchanger
    class StorageTank
    class ProcessTrain

    Equipment <|-- RotatingEquipment
    Equipment <|-- StaticEquipment
    RotatingEquipment <|-- Compressor
    RotatingEquipment <|-- Pump
    StaticEquipment <|-- HeatExchanger
    StaticEquipment <|-- StorageTank
    Equipment "many" --> "1" ProcessTrain : locatedIn

    note for RotatingEquipment "disjoint with StaticEquipment"
```

Run it: [`src/s03_ontology_owl.py`](src/s03_ontology_owl.py)

## 04 · Querying with SPARQL

SPARQL is to RDF what SQL is to relational tables — `SELECT`, `ASK`,
`CONSTRUCT`, and aggregation all work the way you'd expect.

Run it: [`src/s04_sparql_queries.py`](src/s04_sparql_queries.py)

## 05 · Reasoning and inference

A reasoner walks the ontology's logic (e.g. `subClassOf` chains) and
materializes facts that were never explicitly asserted.

```mermaid
sequenceDiagram
    participant Data as Asserted facts
    participant Onto as Ontology axioms
    participant Reasoner as OWL-RL Reasoner
    participant KG as Knowledge Graph

    Data->>KG: Compressor101 rdf:type Compressor
    Onto->>KG: Compressor subClassOf RotatingEquipment
    Onto->>KG: RotatingEquipment subClassOf Equipment
    KG->>Reasoner: expand()
    Reasoner-->>KG: + Compressor101 rdf:type RotatingEquipment
    Reasoner-->>KG: + Compressor101 rdf:type Equipment
    Note over KG: Facts now queryable that were never written by hand
```

Run it: [`src/s05_reasoning_inference.py`](src/s05_reasoning_inference.py)

## 06 · Data quality with SHACL

SHACL shapes constrain what "valid data" means for a class, and a
validator reports precise violations — critical once more than one team
is writing to the same graph.

Run it: [`src/s06_shacl_validation.py`](src/s06_shacl_validation.py)

## 07 · End-to-end pipeline

Modules 01–06 combined into one pipeline: **ingest → validate → reason →
query**.

```mermaid
flowchart TB
    A[Tabular records] --> B[Map to RDF triples]
    B --> C[Merge ontology axioms]
    C --> D{SHACL valid?}
    D -- no --> E[Reject / alert]
    D -- yes --> F[Reasoner: materialize inferred facts]
    F --> G[SPARQL query layer]
    G --> H[Answer]
```

Run it: [`src/s07_knowledge_graph_pipeline.py`](src/s07_knowledge_graph_pipeline.py)

## 08 · Grounding an LLM agent

The payoff for agentic AI: instead of answering from parametric memory,
the agent translates a question into SPARQL, executes it against the
knowledge graph, and answers **only** from the rows it gets back.

```mermaid
sequenceDiagram
    actor User
    participant Agent as LLM Agent
    participant KG as Knowledge Graph

    User->>Agent: "Which equipment is rated above 1000 kW?"
    Agent->>Agent: translate question -> SPARQL (schema-aware)
    Agent->>KG: run_sparql(query)
    KG-->>Agent: rows: Compressor101 (3200kW), Compressor102 (3200kW)
    Agent-->>User: "Compressor101 and Compressor102, both 3200 kW."
    Note over Agent,KG: If the query returns nothing, the agent says so —<br/>it never fills the gap with a guess.
```

This module's `translate_question()` is a small deterministic template
matcher so the whole tutorial runs with **no API key required**. The
`NL_TO_SPARQL_SYSTEM_PROMPT` constant in the module is the exact prompt
you'd hand a real model (e.g. Claude) to replace it with genuine NL
understanding — everything downstream is unchanged, which is the point of
grounding: the semantic layer, not the model, is what makes the answer
trustworthy.

Run it: [`src/s08_llm_ontology_grounding.py`](src/s08_llm_ontology_grounding.py)

---

## Getting started

### Prerequisites

- Python 3.10+
- pip

### Setup

```bash
git clone <this-repo-url>
cd semantics-ontology-tutorial
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Run everything

```bash
python run_all.py
```

### Run a single module

```bash
python src/s04_sparql_queries.py
```

### Run the test suite

```bash
pytest -v
```

---

## Project structure

```
semantics-ontology-tutorial/
├── src/
│   ├── s01_rdf_basics.py
│   ├── s02_building_graphs.py
│   ├── s03_ontology_owl.py
│   ├── s04_sparql_queries.py
│   ├── s05_reasoning_inference.py
│   ├── s06_shacl_validation.py
│   ├── s07_knowledge_graph_pipeline.py
│   └── s08_llm_ontology_grounding.py
├── tests/                 # pytest suite covering every module
├── data/                  # generated .ttl / .owl artifacts (git-ignored outputs)
├── run_all.py              # runs all 8 modules in sequence
├── requirements.txt
└── README.md
```

## Tech stack

| Concern              | Library     |
|-----------------------|-------------|
| RDF graphs             | [rdflib](https://rdflib.readthedocs.io/) |
| OWL ontology authoring | [owlready2](https://owlready2.readthedocs.io/) |
| Reasoning (OWL-RL)     | [owlrl](https://github.com/RDFLib/OWL-RL) |
| SHACL validation       | [pyshacl](https://github.com/RDFLib/pySHACL) |
| Testing                | [pytest](https://docs.pytest.org/) |

## License

[MIT](LICENSE)


---


### Thank you for reading

#### Please consider giving a star if you find the repo useful. Thank you.

---

### **AUTHOR'S BACKGROUND**
### Author's Name:  Emmanuel Oyekanlu
```
Skillset:   I have experience spanning several years in data science, enterprise AI architecture and solutions, developing scalable enterprise data pipelines,
enterprise solution architecture, architecting enterprise systems data and AI applications,
software and AI solution design and deployments, data engineering, industrial intelligent vision systems, high performance computing (GPU, CUDA), machine learning,
NLP, Agentic-AI and LLM applications as well as deploying scalable solutions (apps) on-prem and in the cloud.

I can be reached through: manuelbomi@yahoo.com

Publications:  https://scholar.google.com/citations?user=S-jTMfkAAAAJ&hl=en
LinkedIn:  https://www.linkedin.com/in/emmanuel-oyekanlu-6ba98616
Github:  https://github.com/manuelbomi

```
[![Icons](https://skillicons.dev/icons?i=aws,azure,gcp,scala,mongodb,redis,cassandra,kafka,anaconda,matlab,nodejs,django,py,c,anaconda,git,github,mysql,docker,kubernetes&theme=dark)](https://skillicons.dev)



