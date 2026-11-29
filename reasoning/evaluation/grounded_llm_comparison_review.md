# Answer-key review: paired OpenAI run

- Model: `gpt-4o-mini`
- Run timestamp (UTC): `2026-11-29T14:57:29.281206+00:00`
- Review date: 2026-11-29

## Rubric

A response is **factually correct** when its stated corpus-specific values agree with the stored query answer rows. Accurate top-ranked subsets count as correct even when they omit lower-ranked rows; omissions are captured separately by answer-row coverage. A baseline that does not answer from the specified corpus is incorrect for this task. Unsupported-claim review flags claims that are outside the answer key or lack support in supplied context. Citation validity is measured independently against the evidence IDs actually supplied to the model.

These labels were prepared by the coding assistant by comparing saved responses with the local query answer rows. They are not independent human annotations; the project team should confirm the labels before course submission. The ten-question sample is the original CQ1-CQ10 set, not a random benchmark.

## Results

- LLM-only factual correctness: **0/10 (0%)**.
- KG-grounded factual correctness: **10/10 (100%)**.
- Grounded responses with valid evidence citations: **9/10 (90%)**.
- Cited answer rows with valid IDs: **72/619 (11.6%)**.
- Unsupported-claim flags: LLM-only **10/10**; grounded **0/10**. Citation integrity is scored separately; CQ7 has invalid evidence IDs.

| CQ | Baseline | Grounded | Valid citations | Cited rows / answer rows | Review note |
|---|---|---|---|---:|---|
| CQ1 | Incorrect | Correct | Valid | 8/8 | Grounded answer reproduces all eight venue counts and ranking. Baseline is generic and does not answer from this PSL corpus. |
| CQ2 | Incorrect | Correct | Valid | 12/12 | Grounded answer reproduces all twelve season counts. Baseline gives an unsourced typical season count and does not answer the corpus question. |
| CQ3 | Incorrect | Correct | Valid | 2/8 | Grounded answer gives the two highest-ranked teams with correct counts, but omits six answer-key rows. Baseline discusses international cricket and is out of scope. |
| CQ4 | Incorrect | Correct | Valid | 5/20 | Grounded answer gives the five highest-ranked batters with correct run counts, but omits fifteen answer-key rows. Baseline discusses career records outside this corpus. |
| CQ5 | Incorrect | Correct | Valid | 5/20 | Grounded answer gives the five highest boundary-run totals correctly, but omits fifteen answer-key rows. Baseline names players without answering from this corpus. |
| CQ6 | Incorrect | Correct | Valid | 10/10 | Grounded answer reproduces all ten inferred specialists and counts. Baseline names bowlers without applying the project's rule or dataset. |
| CQ7 | Incorrect | Correct | Invalid | 0/3 | Grounded answer gives all three phase totals correctly, but cites E0001-E0003 rather than the provided evidence IDs, so citation validation fails. Baseline is generic and uses non-PSL phase descriptions. |
| CQ8 | Incorrect | Correct | Valid | 10/30 | Grounded answer gives the ten highest matchup totals correctly, but omits additional answer-key rows. Baseline names unrelated international matchups. |
| CQ9 | Incorrect | Correct | Valid | 12/500 | Grounded answer reproduces twelve displayed dismissal records that match the corresponding answer-key rows; the source query export is capped at 500 rows, so the answer is partial. Baseline only describes the concept and supplies no corpus records. |
| CQ10 | Incorrect | Correct | Valid | 8/8 | Grounded answer gives all eight venue averages, rounded to two decimals, with matching rank order. Baseline does not provide data. |

## Interpretation

On these ten questions, adding retrieved CricketKG evidence changed the responses from generic or out-of-scope baseline answers to factually correct corpus-specific answers. Grounded factual correctness does not imply completeness: CQ3-CQ5 and CQ8 provide accurate subsets. CQ7's numeric answer is correct but its citations do not identify the supplied evidence, so it fails the independent citation check. These results are descriptive for one model, one prompt setup, and this fixed question set; they do not establish general performance or causal superiority.
