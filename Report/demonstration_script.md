# CricketKG Iteration 2 demonstration script

**Target length:** 4–5 minutes
**Project:** AI-3001 KRR, Section BAI-5A
**Status:** Retrieval, graph reasoning, and abstention are verified. The paired `gpt-4o-mini` run and a manual review are complete; show the saved genuine outputs and disclose the coverage/citation limits below.

## 0:00–0:30 — Frame the project

“CricketKG converts Pakistan Super League ball-by-ball records into an RDF knowledge graph. It combines SPARQL, explicit rule-based inference, bounded multi-hop path search, and a retrieval interface that shows its evidence. The current corpus contains 357 matches and 83,799 deliveries.”

Show the dataset overview chart and briefly identify the entities/relations in the Protégé classes screenshot.

## 0:30–1:15 — Show an auditable SPARQL result

Open the selected GraphDB verification screenshot for Query 13. Explain that it demonstrates the query and a returned result view capped at 500 rows. State that the saved local query runner produced all fourteen CSV outputs and they matched the Iteration 1 baseline; this screenshot is one selected GraphDB verification, not evidence of fourteen separate GraphDB runs.

## 1:15–2:15 — Demonstrate KG traversal

From the project root, run:

```powershell
python -m reasoning.evaluation.run_multihop_examples
```

Show an example route and its explicit predicates, source match ID, and delivery provenance. Explain that each edge exists in the RDF graph; the relation across the path is derived by traversal. Five requests spanning two to seven hops were compared with SPARQL endpoint oracles. All 3,008 stored paths passed source-edge and URI checks.

## 2:15–3:00 — Explain one rule-inferred fact

Show a materialized inference record and the rule/threshold that produced it. Describe it as a CricketKG project heuristic based on the included dataset, not an official cricket classification. Show the supporting player, delivery, match, and threshold evidence.

## 3:00–3:45 — Show the evidence interface and abstention

Run:

```powershell
python -m streamlit run application/app.py
```

Ask a supported question and point to the retrieval route and evidence cards. Then ask: “What will Babar Azam score in the next PSL final?” The verified behavior is zero evidence and a no-answer notice. This demonstrates that the assistant does not fabricate future performance from historical records.

## 3:45–4:30 — Show the measured comparison

“We ran the original ten questions with the same `gpt-4o-mini` model for question-only and evidence-grounded prompts. On this fixed set, manual review found 0 of 10 question-only answers factually correct for the dataset, versus 10 of 10 grounded answers with correct stated values. Nine grounded answers passed evidence-ID validation; CQ7 had correct totals but used invalid citation IDs. Some answers are partial: valid cited rows cover 72 of 619 answer-key rows, so the 10/10 fact score does not mean every response was exhaustive. This is one manually reviewed project sample, not a general benchmark.”

Show `reasoning/evaluation/grounded_llm_comparison_review.md`, then open one saved pair from `grounded_llm_comparison.json` (CQ3 is a clear example of a generic baseline and a correct but partial grounded answer). Do not expose `.env` or API keys.

## Before recording

- Start from a clean terminal at the repository root; hide `.env` and API keys from screen capture.
- Use repository artifacts and screenshots; do not imply selected screenshots represent all external endpoint runs.
- Do not rerun the live comparison during recording; its real outputs are already saved.
- Capture one continuous 3–5 minute recording with readable terminal output.
- Upload the recording to the course-approved location and add its real share URL to the submission checklist.
