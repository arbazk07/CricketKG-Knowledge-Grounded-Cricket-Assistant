# Iteration 1 regression results

Date: 2026-11-23 (PKT)
Environment: Python 3.14, RDFLib 7.6.0, Windows.
Command: `python scripts/validate_iteration1.py` after rebuilding the graph, inferences and query exports.

## Passed checks

| Check | Result |
|---|---|
| Cricsheet ZIP CRC | Passed |
| Source README and ODC-By license | Present in archive |
| Source SHA-256 | Matches preserved manifest |
| Match JSON count | 357 |
| Delivery count | 83,799 |
| Ontology parse | 118 triples, 19 OWL classes |
| Match-level RDF chunks | 357 parsed successfully |
| Match and delivery integrity | Match IDs, namespaces, batter/bowler delivery links and dismissal targets verified |
| Combined A-Box statement count | 1,086,248 |
| Inference | 1,155 triples; graph-isomorphic to tagged Iteration 1 |
| Inferred classifications and relations | 10 death-over specialists; 99 repeated-dismissal relations |
| SPARQL regression | All 14 queries re-executed; all 14 CSV outputs exactly match tagged Iteration 1 rows |

The query runner ran the relevant instance queries once per match chunk (357 runs each), then merged aggregation values globally so global `HAVING`, ranking and `LIMIT` behavior is preserved. Inference queries use the derived graph plus labels collected from match chunks.

## Resource limitation

Loading the complete 1,086,248-triple A-Box into RDFLib's default memory store failed with `MemoryError` on this host. A disk-backed Oxigraph experiment also exceeded the process allocation, and a SQLAlchemy store ingest was too slow to continue. The validated conversion, inference, and SPARQL workflow therefore uses match-sized RDFLib graphs. This avoids claiming that the full graph was parsed monolithically.

## GraphDB evidence scope

The supplied GraphDB Workbench screenshots cover selected Q11–Q13 work and the visual graph. The complete 14-query regression above was executed locally through RDFLib; it is not described as a full GraphDB execution.
