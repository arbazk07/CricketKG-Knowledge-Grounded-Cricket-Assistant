# Iteration 1 technical baseline — preliminary inspection

Date inspected: 2026-11-23 (PKT)

## Scope inspected

The workspace contains the extracted `CricketKG_Iteration1_CricketKG` submission tree, two instructor DOCX briefs at the workspace root, and an embedded `Dataset/source/psl_json.zip`. No separate Iteration 1 submission ZIP is present. The original project files are preserved in the first Git commit and the `iteration-1-submission` tag.

## Components found

- Cricsheet PSL ZIP, converter, Turtle instance graph, and source/license materials inside the ZIP.
- Turtle ontology, derived facts, rule materializer, inference proof CSV/Markdown.
- Fourteen SPARQL files, fourteen CSV results, execution log, and competency question mapping.
- Protégé and selected GraphDB screenshots, plus an overview visualization.
- README, package manifest, validation summary, and prior progress report.

## Recorded baseline claims (not yet independently re-executed)

The package README and MANIFEST record 357 match JSON files, 83,799 deliveries, 1,086,248 instance triples, 118 ontology triples, 1,155 derived triples, and 19 declared ontology classes. They also record 14 SPARQL outputs and RDFLib 7.6.0. These figures are treated as claims pending clean pipeline execution and independent checks; screenshots and report statements are not execution proof.

## Verified so far

- The files named above exist; instance Turtle is approximately 35.9 MB and source ZIP approximately 1.5 MB.
- The initial Git commit contains the complete extracted submission tree, including original source archive and reports. Commit: `3c25eb46fdabf901ce882ec940f79bee7ff8e20d`; tag: `iteration-1-submission`.
- Static inspection confirms the converter maps match/innings/over/delivery/dismissal entities and source match IDs, and the inference script derives two threshold-based relations from event facts. The inference thresholds are project-defined heuristics.
- The README correctly distinguishes RDFLib executions from selected GraphDB screenshots.

## Not yet verified by execution

Archive integrity and license contents; match and delivery counts; ontology and A-Box parseability and counts; converter reproducibility; inference reproducibility and URI integrity; all fourteen SPARQL query executions and result equivalence; screenshot claims.

## Initial issues and risks

- The converter and graph use the `http://example.org/cricketkg#` namespace; confirm this is intentional and document it as a project URI namespace.
- Player/team labels and relationships are built from match metadata and deliveries; assess identity consistency and dataset edge cases during the regression pass.
- The existing GraphDB evidence covers selected queries only, as the README states.
- GitHub CLI is unavailable and the GitHub connector is not connected, so no remote repository can yet be created or pushed. The local Iteration 1 snapshot and tag are ready.

## Reuse plan

Retain the ontology, RDF graph, source ZIP, fourteen CQs/queries, symbolic rules, evidence, and existing conversion pipeline unless regression checks identify a concrete defect. Build Iteration 2 alongside these components.
