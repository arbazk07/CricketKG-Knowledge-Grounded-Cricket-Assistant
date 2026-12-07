# CricketKG

**Knowledge-grounded T20 tactical scouting and matchup reasoning**

AI-3001 Knowledge Representation and Reasoning · FAST-NUCES · Fall 2026

CricketKG converts the Cricsheet Pakistan Super League (PSL) ball-by-ball archive into an RDF knowledge graph. It combines SPARQL analytics, explicit rule-based inference, bounded multi-hop path reasoning, and a Streamlit assistant that retrieves graph evidence before generating an answer.

## Project results

| Component | Result |
| --- | ---: |
| PSL match files | 357 |
| Delivery records | 83,799 |
| Explicit instance statements | 1,086,248 |
| Ontology statements / declared classes | 157 / 19 |
| Materialized inference statements | 1,155 |
| Competency questions and SPARQL exports | 14 / 14 |
| Multi-hop examples and validated paths | 5 / 3,008 |
| Automated unit tests | 12 passing |

The counts describe the included Cricsheet archive and project rules. Inference thresholds are project-defined heuristics, not official cricket classifications. The source ZIP, attribution README, and ODC-By license are retained under `Dataset/source/`.

## What the system does

- **Builds the graph:** converts one match at a time, writes match-sized Turtle chunks, and uses SQLite deduplication to keep peak memory bounded.
- **Answers competency questions:** executes fourteen SPARQL query files over the match chunks and merges dataset-wide aggregates consistently.
- **Provides an event-correct dismissal lookup:** the live demo query in `Queries/15_credited_dismissals_with_provenance.rq` follows `dismissedPlayer` from the dismissal event and excludes dismissals not credited to the bowler.
- **Derives explicit rule results:** materializes death-over specialist classifications and repeated batter-bowler dismissal relations with proof records.
- **Explains connected facts:** explores predicate-constrained, simple RDF paths from two to seven hops and returns edge-by-edge provenance.
- **Retrieves evidence for questions:** routes supported question patterns to graph traversal or query result rows, then builds a cited context for the configured LLM.
- **Abstains without evidence:** the answer generator does not call the model if retrieval returns no evidence.

```mermaid
flowchart LR
    A[Cricsheet PSL JSON] --> B[Chunked RDF conversion]
    B --> C[(Match graph chunks)]
    C --> D[SPARQL query runner]
    C --> E[Symbolic inference]
    C --> F[Bounded path reasoner]
    D --> G[Evidence retrieval]
    E --> G
    F --> G
    G --> H[Evidence context]
    H --> I[LLM answer with evidence IDs]
    G --> J[No-evidence abstention]
```

## Requirements

- Python 3.10 or later
- Dependencies listed in `requirements.txt`
- OpenAI API key for live answer generation and the paired model comparison (Gemini is also supported)
- GraphDB Workbench and Protégé for the live course demonstration and ontology/graph inspection

## Setup

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` locally and set `OPENAI_API_KEY`. The default provider settings are:

```dotenv
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=your_key_here
```

The `.env` file is ignored by Git. Never commit an API key or paste it into the source files.

## Rebuild the knowledge graph

Run these commands in order from the repository root:

```powershell
python Dataset/convert_cricsheet_to_rdf.py
python Inference/materialize_inferences.py
python Queries/run_queries.py
python scripts/build_entity_index.py
```

The converter regenerates the instance graph and ignored match-sized chunks from the bundled source archive. The inference stage produces derived facts and proof records. The query runner refreshes all fourteen CSV exports. The entity index supports query-time retrieval.

## Run the assistant

```powershell
python -m streamlit run application/app.py
```

The project site has six views: an overview dashboard, a graph path explorer, a reasoning lab, a rulebook with source proofs, the evidence-grounded assistant, and the paired evaluation. The overview charts read the saved SPARQL outputs; the path and inference pages use the saved graph evaluation records. The assistant displays the selected retrieval route, answer, evidence, and provenance. An API key is needed to generate natural-language answers; graph retrieval and evidence inspection can be run without one. See [the 20-minute viva guide](Report/demo_viva_guide.md) for the live GraphDB, Protégé, diagram, and app sequence.

## Deploy for free

The Streamlit site can be hosted on [Streamlit Community Cloud](https://share.streamlit.io/). Connect the GitHub repository, select the `master` branch and use `application/app.py` as the app file. In Advanced settings, select Python 3.12 and add these values in the Secrets field, replacing the API key placeholder with your own key:

```toml
LLM_PROVIDER = "openai"
LLM_MODEL = "gpt-4o-mini"
OPENAI_API_KEY = "your_key_here"
```

Keep the actual key in Community Cloud's secrets settings; do not add it to GitHub. Community Cloud hosting is free, but OpenAI API usage is billed separately to the configured account. Apps without traffic may sleep until a visitor opens them again. See the [Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) and [secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).

## Run the evaluation and validation

```powershell
python -m unittest discover -s tests -v
python scripts/validate_iteration1.py
python -m reasoning.evaluation.run_multihop_examples
python scripts/validate_multihop_outputs.py
python -m reasoning.evaluation.run_grounded_llm_comparison
python scripts/review_grounded_llm_comparison.py
```

The paired model runner saves the full question-only and evidence-grounded responses, run metadata, retrieval routes, and evidence IDs. The answer-key review compares those responses with the stored query rows. The recorded `gpt-4o-mini` run found 0/10 question-only and 10/10 grounded factual-answer matches on the fixed ten-question set, with 9/10 grounded citations valid. Valid cited rows covered 72 of 619 answer-key rows (11.6%), so the factual-match score does not measure completeness. See `reasoning/evaluation/grounded_llm_comparison_review.md` for the complete rubric and per-question results.

## Repository map

| Path | Purpose |
| --- | --- |
| `Dataset/` | Conversion code and bundled Cricsheet PSL source archive |
| `Ontology/` | Turtle schema and Protégé screenshots |
| `RDF_Knowledge_Graph/` | Explicit instance graph |
| `Inference/` | Rules, derived triples, proof tables, and materialization code |
| `Queries/` | Competency questions, SPARQL, CSV results, and selected GraphDB evidence |
| `reasoning/multi_hop/` | Predicate-constrained path traversal engine |
| `reasoning/evaluation/` | Saved paths, metrics, live paired responses, and answer-key review |
| `application/` | Streamlit interface, retrieval, context construction, and provider adapters |
| `tests/` | Unit tests for routing, evidence, citations, abstention, and path traversal |
| `Report/` | Consolidated report, PDF, reproducibility notes, and demo run sheet |

For the oral demo, open [the full viva guide](Report/demo_viva_guide.md) and the editable [TBox diagram](Ontology/cricketkg_tbox.drawio). Query 15 is a corrected event-level demonstration query; the fourteen original CQ exports and the paired evaluation remain preserved as the historical regression baseline.

## Build the editable report

```powershell
python Report/build_iteration2_report.py
```

The script regenerates the DOCX and its grayscale charts from the saved project outputs. Open the DOCX in Microsoft Word or LibreOffice and export it as PDF after updating the table of contents.

## Source and repository

Repository: [arbazk07/CricketKG-Knowledge-Grounded-Cricket-Assistant](https://github.com/arbazk07/CricketKG-Knowledge-Grounded-Cricket-Assistant)
The `iteration-1-submission` tag preserves the original Iteration 1 baseline. The consolidated technical report in `Report/` records the methods, evaluation results, evidence sources, and reproduction steps.

## Data attribution

The bundled PSL archive is from Cricsheet and is distributed with its source README and Open Data Commons Attribution License. Retain the included attribution and license when using or redistributing the dataset.
