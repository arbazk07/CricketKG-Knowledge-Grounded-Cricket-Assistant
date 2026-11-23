# CricketKG — Iteration 1 Progress Report

**Project:** CricketKG — Pakistan Super League tactical scouting knowledge graph  
**Team:** Muhammad Taha Ehtisham (24p-0008), Arbaz Khan (24p-0047), Muhammad Izen Ali (21i-0320)  
**Section:** BAI-5A  
**Report date:** 15 November 2026

## Completed work

- Integrated the Cricsheet Pakistan Super League JSON archive. The source archive contains **357 match JSON files** and identifies JSON format version 1.3.0. The original archive, source README, and ODC-By license are retained under `Dataset/source/`.
- Rebuilt the ETL pipeline with match-ID-based URIs and ball-by-ball events. It generated **357 matches, 83,799 delivery records, and 1,086,248 explicit instance triples**.
- Prepared the ontology with **19 declared classes** and object/datatype properties, including subclass and symmetric-property schema constructs. The ontology is available in Turtle format and its Protégé screenshots are included under `Ontology/Screenshots/`.
- Prepared **14 competency questions** and mapped them to graph paths and SPARQL queries. The set includes multi-hop, inference, aggregation, filtering, and exact event-level questions.
- Authored **14 SPARQL queries**. All 14 were executed locally with RDFLib 7.6.0; each query has a corresponding CSV result and the execution log is included under `Queries/results/`.
- Materialized two project-defined, source-backed inference rules: `DeathOverSpecialist` (at least 30 bowler-credited wickets in overs 16–20 across at least 10 matches) and `hasDominantMatchupAgainst` (at least 3 bowler-credited dismissals of a batter across at least 3 matches). The thresholds are project heuristics, not official cricket classifications. Proof files include counts, match IDs, and source delivery-event URIs.
- Included GraphDB evidence: a GraphDB Workbench visual-graph screenshot under `Visualizations/`, and selected GraphDB SPARQL verification screenshots for Q11–Q13 under `Queries/Verifications/`. The full set of 14 CSV outputs was generated reproducibly with RDFLib.
- Generated a PSL overview chart from the executed query outputs and documented URI construction, data transformation, and rebuild commands.

## Dataset, graph, and query totals

| Item | Verified package value |
|---|---:|
| Source PSL match files | 357 |
| Delivery records | 83,799 |
| Explicit instance triples | 1,086,248 |
| Ontology triples | 118 |
| Derived inference triples | 1,155 |
| SPARQL queries with CSV outputs | 14 / 14 |
| Inference rules | 2 |

The instance, ontology, and derived triple counts are reported separately to avoid conflating asserted data with schema and materialized inference statements.

## Verification notes

- The GraphDB visual graph screenshot identifies GraphDB 11.5.1 and shows a player-centred graph neighbourhood. Selected inference-dependent and multi-hop SPARQL results are shown in the GraphDB Workbench screenshots.
- The reproducible full-query execution log and all 14 CSV files were generated locally with RDFLib 7.6.0. They should not be described as 14 GraphDB screenshots or as proof that every query was run in GraphDB.
- The rule thresholds are explicitly defined project heuristics. An inferred classification means the entity satisfies those rules over this dataset; it is not an official performance label.
- Q13 is intentionally limited to 500 returned event rows for a manageable demonstration output; its CSV is not a claim that the dataset contains only 500 dismissals.

## Reproducibility

From the project root, install RDFLib 7.6.0 and run:

```bash
python Dataset/convert_cricsheet_to_rdf.py
python Inference/materialize_inferences.py
python Queries/run_queries.py
```

The converter reads the bundled source archive and regenerates the explicit instance graph. The inference script regenerates derived facts and proof records. The query runner executes the 14 `.rq` files and refreshes their CSV outputs.

See `README.md` and `MANIFEST.md` for source attribution, file layout, hashes, and execution details.
