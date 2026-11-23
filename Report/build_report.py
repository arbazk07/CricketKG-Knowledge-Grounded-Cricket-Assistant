from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.65); sec.bottom_margin = Inches(0.65)
sec.left_margin = Inches(0.75); sec.right_margin = Inches(0.75)
doc.styles["Normal"].font.name = "Arial"
doc.styles["Normal"].font.size = Pt(9.5)

p = doc.add_heading("CricketKG — Iteration 1 Progress Report", 0)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph("Pakistan Super League tactical scouting knowledge graph")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].bold = True
doc.add_paragraph("Team: Muhammad Taha Ehtisham (24p-0008), Arbaz Khan (24p-0047), Muhammad Izen Ali (21i-0320) | Section: BAI-5A")
doc.add_paragraph("Report date: 15 November 2026")

doc.add_heading("Completed work", 1)
bullets = [
    "Integrated the Cricsheet PSL JSON archive: 357 match files, JSON format version 1.3.0. The source archive, README, and ODC-By license are retained in Dataset/source/.",
    "Generated 357 matches, 83,799 delivery records, and 1,086,248 explicit instance triples using the match-ID-based RDF conversion pipeline.",
    "Prepared an ontology with 19 declared classes, object/datatype properties, subclass and symmetric-property constructs. Protégé screenshots are included.",
    "Prepared 14 competency questions mapped to graph paths and SPARQL queries, covering multi-hop, inference, aggregation, filtering, and event-level questions.",
    "Executed all 14 SPARQL queries locally with RDFLib 7.6.0. Each query has a CSV result and the execution log is included.",
    "Materialized two source-backed, project-defined rules: DeathOverSpecialist and hasDominantMatchupAgainst. Proofs include counts, match IDs, and source delivery-event URIs.",
    "Included GraphDB Workbench visual-graph evidence and selected GraphDB query-verification screenshots for Q11–Q13. The complete 14-query CSV set was generated reproducibly with RDFLib.",
    "Generated a PSL overview chart and documented URI design, transformation, source attribution, and rebuild instructions."
]
for item in bullets:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("Dataset, graph, and query totals", 1)
table = doc.add_table(rows=1, cols=2)
table.style = "Light Shading Accent 1"
table.rows[0].cells[0].text = "Item"
table.rows[0].cells[1].text = "Verified value"
for a, b in [
    ("Source PSL match files", "357"),
    ("Delivery records", "83,799"),
    ("Explicit instance triples", "1,086,248"),
    ("Ontology triples", "118"),
    ("Derived inference triples", "1,155"),
    ("SPARQL queries with CSV outputs", "14 / 14"),
    ("Inference rules", "2"),
]:
    cells = table.add_row().cells
    cells[0].text = a; cells[1].text = b

doc.add_paragraph("Instance, ontology, and derived triple counts are reported separately so asserted data is not conflated with schema and materialized inference statements.")

doc.add_heading("Verification notes", 1)
for item in [
    "The GraphDB visual-graph screenshot identifies GraphDB 11.5.1 and shows a player-centred graph neighbourhood. Selected inference-dependent and multi-hop results are shown in GraphDB Workbench screenshots.",
    "All 14 CSV outputs and the execution log were generated locally with RDFLib 7.6.0. They are not represented as 14 GraphDB screenshots or as proof that every query was run in GraphDB.",
    "The inference thresholds are project-defined heuristics, not official cricket classifications.",
    "Q13 is limited to 500 returned event rows for a manageable demonstration output; its CSV is not a claim that the full dataset contains only 500 dismissals."
]:
    doc.add_paragraph(item, style="List Bullet")

doc.add_heading("Reproducibility", 1)
doc.add_paragraph("From the project root, install RDFLib 7.6.0 and run:")
for cmd in [
    "python Dataset/convert_cricsheet_to_rdf.py",
    "python Inference/materialize_inferences.py",
    "python Queries/run_queries.py",
]:
    p = doc.add_paragraph()
    r = p.add_run(cmd); r.font.name = "Consolas"; r.font.size = Pt(9)
doc.add_paragraph("The converter regenerates the explicit instance graph from the bundled source archive. The inference script regenerates derived facts and proof records. The query runner executes the 14 SPARQL files and refreshes their CSV outputs.")
doc.add_paragraph("See README.md and MANIFEST.md for source attribution, file layout, hashes, and execution details.")
doc.save(ROOT / "Report" / "Progress_Report.docx")
print("Updated Progress_Report.docx")
