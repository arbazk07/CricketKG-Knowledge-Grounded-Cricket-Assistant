# Iteration 1 technical baseline

Inspection and regression date: 2026-11-23 (PKT)

## Supplied materials and preserved history

The workspace contained the extracted `CricketKG_Iteration1_CricketKG` project and two instructor DOCX briefs. The source Cricsheet PSL archive is bundled at `Dataset/source/psl_json.zip`; no separate submitted ZIP was present at the workspace root. The original package is preserved at Git commit `3c25eb46fdabf901ce882ec940f79bee7ff8e20d` and tag `iteration-1-submission`. A preliminary baseline note followed it before Iteration 2 changes.

## Existing implementation

- Cricsheet JSON format 1.3.0 data, original README and ODC-By license.
- `Dataset/convert_cricsheet_to_rdf.py` transforms match, venue, team, player, innings, over, delivery and dismissal information into the `http://example.org/cricketkg#` namespace.
- `Ontology/cricketkg_ontology.ttl` defines the 19-class schema, object and datatype properties, subclasses and a symmetric property.
- Fourteen competency questions and fourteen SPARQL query files with CSV outputs.
- Two project-defined symbolic rules: death-over specialist threshold classification and repeated batter-bowler dismissal relation.
- Inferred facts, proof examples, visualizations, selected GraphDB screenshots, Protégé screenshots, prior progress report, README and package manifest.

## Execution-verified baseline

The source ZIP passed CRC integrity validation, contains `README.txt` and `LICENSE.txt`, and has SHA-256 `59222dd5bec34d7a1d4510f49bbfad3a98bed21582865afe061c91defeeabef0`. Independent source traversal counted 357 JSON matches and 83,799 deliveries. The ontology parsed as Turtle with 118 triples and 19 declared OWL classes.

The converter was changed to process one match at a time, emit match-level Turtle chunks, and use a temporary SQLite key table to deduplicate global assertions without retaining the complete RDFLib graph in RAM. The rebuilt combined instance file contains 1,086,248 triple statements. It creates 357 match chunks, which each parse successfully.

The inference pipeline was changed to aggregate rule inputs across match chunks. It reproduced the tagged Iteration 1 derived graph exactly by RDF graph isomorphism: 1,155 triples, 10 death-over specialist classifications, and 99 repeated-dismissal relations.

The query runner executed the SPARQL query set over match-sized graphs and merged results at dataset level. It ran all fourteen queries and all fourteen regenerated CSVs matched the tagged Iteration 1 CSV rows exactly (headers and row multisets), including the 500-row venue-dismissal result.

`python scripts/validate_iteration1.py` passed archive integrity, source hashes and counts, ontology parsing and counts, chunk parsing and relationship checks, combined statement count, inference graph isomorphism, and all fourteen query output comparisons. Details are recorded in `iteration1_validation.md`.

## Verified evidence and limits

The README correctly says all fourteen original local query CSVs were generated with RDFLib and distinguishes those from selected GraphDB Workbench screenshots. GraphDB screenshots evidence selected queries and a visual graph only; they do not establish that all fourteen queries ran in GraphDB.

A direct RDFLib parse of the entire 1.08M-triple combined graph exceeded this host process's memory allocation. The whole-graph in-memory path is therefore not a supported local execution mode here. The chunked pipeline parses every match graph, validates structural relations per chunk, reproduces inference exactly, and re-executes all queries with exact result equivalence. The combined file was validated by its generated one-statement-per-line serialization count rather than a monolithic in-memory parse.

## Reuse and Iteration 2 direction

Keep the original source, ontology, CQ definitions, SPARQL files, inference vocabulary, and evidence. Use the match-chunk execution path for reproducible processing on modest-memory machines. Modern reasoning and LLM application work can build alongside the existing graph and rules. Do not describe the prior GraphDB evidence as a complete GraphDB execution.
