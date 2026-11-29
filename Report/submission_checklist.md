# Iteration 2 submission checklist

## Verified and ready

- [x] Iteration 1 snapshot preserved at tag `iteration-1-submission`.
- [x] Memory-bounded data conversion and query workflow documented.
- [x] Fourteen local query result CSVs re-executed and row-equivalent to the Iteration 1 baseline.
- [x] Inference graph validated against the Iteration 1 output.
- [x] Five multi-hop cases evaluated against SPARQL endpoint oracles; 3,008 returned paths checked against source graph/archive records.
- [x] Assistant retrieval UI and no-evidence abstention checked.
- [x] OpenAI provider used for the paired evaluation (`gpt-4o-mini`); local tests passed (12 tests in the recorded regression).
- [x] All ten baseline/grounded pairs saved as genuine API outputs with run metadata.
- [x] Coding-assistant answer-key review completed against stored query rows; correctness, coverage, citation validity, and unsupported claims recorded separately.
- [x] Draft technical report rendered for review; live LLM limitations stated.
- [x] Demonstration run sheet prepared.

## Still required before final submission

- [x] Configure OpenAI locally. The API key remains in ignored `.env` and is not committed.
- [x] Run the paired CQ1–CQ10 comparison and preserve actual raw outputs and run metadata.
- [x] Compare each answer with the stored query rows and compute provisional review metrics.
- [x] Add three genuine model answer examples tied to stored query evidence in the technical report.
- [ ] Confirm each teammate's GitHub username and individual contribution statement.
- [ ] Confirm the instructor's GitHub account and verify collaborator access.
- [ ] Record and upload the 3–5 minute demo; add the actual course-approved video URL here: **pending**.
- [x] Run the repository from a fresh clone at pushed commit `f70253b`; archive, query, inference, path, and unit-test checks passed.
- [x] Replace the report draft label after live evaluation and answer-key review are complete.

## Evaluation summary

For this fixed ten-question set, the coding assistant compared model outputs with stored query answer rows: question-only factual correctness was 0/10; KG-grounded factual correctness was 10/10; grounded citation validation passed 9/10. Accurate answer-row coverage through valid evidence IDs was 72/619 (11.6%), because several answers returned only a top-ranked subset. These are provisional project-side labels, not independent human annotations; have a teammate confirm them before course submission. See `reasoning/evaluation/grounded_llm_comparison_review.md` for the rubric and per-question notes.
