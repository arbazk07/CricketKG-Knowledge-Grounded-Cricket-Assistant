# Project validation and deliverables

## Project baseline

- Original Iteration 1 submission preserved at tag `iteration-1-submission`.
- Cricsheet archive integrity, attribution files, and source manifest verified.
- Rebuilt corpus: 357 matches, 83,799 deliveries, and 1,086,248 explicit instance statements.
- Ontology parse: 157 statements, 19 declared classes, 23 object properties and 20 datatype properties. Project predicates used by the ABox and inference graph are declared with domains and ranges.
- Two project inference rules: 1,155 derived statements, graph-isomorphic to the preserved baseline output.
- All 14 SPARQL result CSVs exactly match the preserved Iteration 1 rows.
- Corrected live dismissal query Q15 reads the dismissed player from the dismissal event and excludes non-bowler-credited dismissal kinds.

## Iteration 2 evaluation

- Five multi-hop examples cover requests from two to seven hops; each matched its SPARQL endpoint oracle.
- All 3,008 saved reasoning paths passed edge, source-match, and delivery-reference checks.
- Twelve unit tests passed for application routing, evidence handling, abstention, citation checking, and path traversal.
- Clean-checkout validation on commit `1fdfa86` passed the full archive, inference, query, path, and dependency checks.
- Ten paired question-only and evidence-grounded comparisons were saved from the live `gpt-4o-mini` API run.
- Answer-key comparison results: 0/10 question-only factual matches, 10/10 grounded factual matches, 9/10 grounded citation-valid responses, and 72/619 answer rows covered by valid citations.
- The grounded factual-match count measures agreement of stated values; answer-row coverage is reported separately because several answers are partial.

## Project materials

- Consolidated report: `CricketKG_Iteration2_Technical_Report.pdf` and editable DOCX.
- Reproducible environment example: `.env.example`; local `.env` is excluded from version control.
- Demonstration sequence: `demonstration_script.md`.
- Full 20-minute viva guide and editable TBox diagram: `demo_viva_guide.md` and `../Ontology/cricketkg_tbox.drawio`.
- Original GraphDB and Protégé screenshots remain in their source folders and are captioned in the report.

## Team and repository

| Team member | Student ID | GitHub account |
| --- | --- | --- |
| Muhammad Taha Ehtisham | 24P-0008 | `TahaEhtisham` |
| Arbaz Khan | 24P-0047 | `arbazk07` |
| Muhammad Izen Ali | 21I-0320 | `izenWarraich` |

The repository owner `arbazk07` has administrator access. Write-access invitations were issued for teammates `TahaEhtisham` and `izenWarraich` and instructor account `mehreenjavaid75-collab`. Development milestones are recorded in the repository commit history without individual contribution claims beyond that history.

Repository: https://github.com/arbazk07/CricketKG-Knowledge-Grounded-Cricket-Assistant
