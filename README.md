# CricketKG — Iteration 1 submission package

## Verified data and artifacts

- **Source:** Cricsheet Pakistan Super League JSON archive, JSON format version 1.3.0. The source archive, README, and ODC-By license are preserved in `Dataset/source/psl_json.zip`.
- **Dataset:** 357 match JSON files, 83,799 delivery records, and **1,086,248 explicit instance triples** in `RDF_Knowledge_Graph/cricketkg_instances.ttl`.
- **Ontology:** `Ontology/cricketkg_ontology.ttl` (19 declared classes; object/datatype properties; subclass and symmetric-property constructs). Protégé screenshots are in `Ontology/Screenshots/`.
- **Queries:** 14 `.rq` files under `Queries/`; all 14 have CSV outputs and an execution log in `Queries/results/`. The complete CSV set was executed locally with RDFLib 7.6.0 over the instance graph plus derived facts.
- **GraphDB evidence:** `Visualizations/Visualize-Graph-URL.JPG` is a GraphDB Workbench visual-graph screenshot. `Queries/Verifications/` contains selected GraphDB Workbench verification screenshots for Q11–Q13. Do not describe the 14 local CSV executions as all having been run in GraphDB.
- **Inference:** two project-defined, source-backed threshold rules, derived triples, proof examples, and source-event references are in `Inference/`.
- **Visualization:** `Visualizations/psl_overview.png` is an analytical chart generated from query outputs; the separate JPG is the GraphDB visual-graph screenshot.

## Rebuild locally

Python 3.10+ is recommended. Install the dependency with `python -m pip install rdflib==7.6.0`, then from this package folder run:

```bash
python Dataset/convert_cricsheet_to_rdf.py
python Inference/materialize_inferences.py
python Queries/run_queries.py
```

The converter reads the bundled ZIP and regenerates the instance TTL in a bounded-memory pass. It also writes ignored match-sized RDF chunks under `results/match_graphs/` for later stages. The inference script processes those chunks one at a time and writes `inferred_facts.ttl` and proof records. The query runner executes the SPARQL query set over each match-sized graph, merges aggregate results globally, and refreshes all 14 query CSVs. The generated chunks and temporary validation stores are ignored by Git.

Run the Iteration 1 regression and multi-hop reasoning examples with:

```bash
python scripts/validate_iteration1.py
python -m unittest discover -s tests -v
python -m reasoning.evaluation.run_multihop_examples
python scripts/validate_multihop_outputs.py
streamlit run application/app.py
```

The multi-hop reasoner implementation is in `reasoning/multi_hop/`; the five actual questions, full paths, provenance, and evaluation metrics are written to `reasoning/evaluation/`. The method and research references are described in `docs/modern_reasoning_research.md`.

## Milestone 3: grounded assistant

Install dependencies from `requirements.txt` and build the ignored entity-to-match index with `python scripts/build_entity_index.py`. Copy `.env.example` to `.env` and add a key locally. The example configuration uses OpenAI with `LLM_PROVIDER=openai`, `LLM_MODEL=gpt-4o-mini`, and `OPENAI_API_KEY`; Gemini is also supported with `LLM_PROVIDER=gemini`, `LLM_MODEL=gemini-3.5-flash-lite`, and `GEMINI_API_KEY`. Launch the interface with `python -m streamlit run application/app.py`. Retrieval works without an LLM credential. The app abstains when no graph-backed evidence is found and displays evidence with provenance. Run the paired ten-question LLM baseline/grounded comparison with `python -m reasoning.evaluation.run_grounded_llm_comparison`; it requires the configured local key. Questions and answer keys come from original CQ1–CQ10 and their verified CSV results. The saved `gpt-4o-mini` run and project-side answer-key review are in `reasoning/evaluation/`; the report separates factual correctness, answer-row coverage, citation validity, and unsupported claims. Design and evaluation limits are in `docs/kg_grounded_llm_research.md`.

## GraphDB and Protégé evidence

- Protégé class/property screenshots are stored in `Ontology/Screenshots/`.
- GraphDB Workbench visual-graph evidence is stored in `Visualizations/Visualize-Graph-URL.JPG`.
- Selected GraphDB query verification screenshots (Q11–Q13) are stored in `Queries/Verifications/`.
- The full 14-query CSV execution log was generated with RDFLib 7.6.0. These CSVs are not all claimed as GraphDB executions.

## Attribution

Cricsheet PSL JSON data is redistributed under the Open Data Commons Attribution License (ODC-By), included in the source ZIP. Cite **Cricsheet, Pakistan Super League JSON data** and retain the included source README and license.
