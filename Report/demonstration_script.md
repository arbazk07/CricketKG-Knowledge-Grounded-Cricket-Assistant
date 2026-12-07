# CricketKG Iteration 2 demonstration script

**Target length:** 4–5 minutes
**Project:** AI-3001 KRR, Section BAI-5A
**Status:** The retrieval, graph reasoning, abstention, and paired `gpt-4o-mini` evaluation have saved artifacts in the repository. Present the answer-key comparison and coverage/citation measures separately.

## 0:00–0:35 — Frame the project

“CricketKG converts Pakistan Super League ball-by-ball records into an RDF knowledge graph. It combines SPARQL, explicit rule-based inference, bounded multi-hop path search, and a retrieval interface that shows its evidence. The current corpus contains 357 matches and 83,799 deliveries.”

Open the CricketKG site and show the overview metrics and the venue, phase, season, and batting charts. Briefly identify the entities and relations in the Protégé class hierarchy.

## 0:35–1:15 — Show an auditable SPARQL result

Open the selected GraphDB verification screenshot for Query 13. Explain that it demonstrates the query and a returned result view capped at 500 rows. State that the saved local query runner produced all fourteen CSV outputs and they matched the Iteration 1 baseline; this screenshot is one selected GraphDB verification, not evidence of fourteen separate GraphDB runs.

## 1:15–2:10 — Demonstrate KG traversal

Open **Graph explorer** and select the Babar Azam dismissal case. Show the full route from player through dismissal event, delivery, over, innings, match, and venue. Explain that each edge exists in the RDF graph; the relation across the path is derived by traversal. The Reasoning lab summarizes the five oracle-checked requests and all 3,008 source-validated paths.

## 2:10–2:50 — Explain one rule-inferred fact

Open **Rulebook** and show the death-over specialist table and a supporting player, delivery, match, and threshold record. Describe the threshold as a CricketKG project heuristic for the included archive.

## 2:50–3:40 — Show the evidence interface and abstention

Run:

```powershell
python -m streamlit run application/app.py
```

Choose the supported dropdown question: “Which PSL venues have the most matches in this dataset?” Point to route `01_matches_by_venue`, the eight evidence records, complete context status, the grounded answer, and the valid citation message. Expand one evidence record and show its query and CSV provenance. Then ask: “What will Babar Azam score in the next PSL final?” The app returns zero evidence and the no-answer notice without calling the model.

## 3:40–4:30 — Show the measured comparison

"We ran the original ten questions with the same `gpt-4o-mini` model for question-only and evidence-grounded prompts. The answer-key comparison found 0 of 10 question-only answers matched the corpus-specific answer rows, while all 10 grounded answers matched the facts they stated. Nine grounded answers passed evidence-ID validation; CQ7 had correct totals but used invalid citation IDs. Some answers are partial: valid cited rows cover 72 of 619 answer-key rows, so the 10/10 factual-match score does not mean every response was exhaustive. This fixed project question set is not a general benchmark."

Show `reasoning/evaluation/grounded_llm_comparison_review.md`, then open one saved pair from `grounded_llm_comparison.json` (CQ3 is a clear example of a generic baseline and a correct but partial grounded answer). Keep `.env` and API keys off screen.

## Before recording

- Start from a clean terminal at the repository root; hide `.env` and API keys from screen capture.
- Use repository artifacts and screenshots; do not imply selected screenshots represent all external endpoint runs.
- Do not rerun the live comparison during recording; its real outputs are already saved.
- Capture one continuous 3–5 minute recording with readable terminal output.
- Upload the recording to the course-approved location and add its real share URL to the submission checklist.
