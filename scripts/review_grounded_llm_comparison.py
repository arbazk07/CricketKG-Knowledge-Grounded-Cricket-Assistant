"""Apply the documented answer-key review to one saved paired model run."""
from __future__ import annotations

import json
import re
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "reasoning" / "evaluation"
SOURCE = EVAL / "grounded_llm_comparison.json"
OUT = EVAL / "grounded_llm_comparison_reviewed.json"
REPORT = EVAL / "grounded_llm_comparison_review.md"
CSV_OUT = EVAL / "grounded_llm_comparison.csv"

# Review is about whether the response answers the specified corpus question.
# Accurate top-ranked subsets count as factually correct; coverage is scored
# separately against all rows in the stored answer key.
REVIEW_NOTES = {
    "CQ1": "Grounded answer reproduces all eight venue counts and ranking. Baseline is generic and does not answer from this PSL corpus.",
    "CQ2": "Grounded answer reproduces all twelve season counts. Baseline gives an unsourced typical season count and does not answer the corpus question.",
    "CQ3": "Grounded answer gives the two highest-ranked teams with correct counts, but omits six answer-key rows. Baseline discusses international cricket and is out of scope.",
    "CQ4": "Grounded answer gives the five highest-ranked batters with correct run counts, but omits fifteen answer-key rows. Baseline discusses career records outside this corpus.",
    "CQ5": "Grounded answer gives the five highest boundary-run totals correctly, but omits fifteen answer-key rows. Baseline names players without answering from this corpus.",
    "CQ6": "Grounded answer reproduces all ten inferred specialists and counts. Baseline names bowlers without applying the project's rule or dataset.",
    "CQ7": "Grounded answer gives all three phase totals correctly, but cites E0001-E0003 rather than the provided evidence IDs, so citation validation fails. Baseline is generic and uses non-PSL phase descriptions.",
    "CQ8": "Grounded answer gives the ten highest matchup totals correctly, but omits additional answer-key rows. Baseline names unrelated international matchups.",
    "CQ9": "Grounded answer reproduces twelve displayed dismissal records that match the corresponding answer-key rows; the source query export is capped at 500 rows, so the answer is partial. Baseline only describes the concept and supplies no corpus records.",
    "CQ10": "Grounded answer gives all eight venue averages, rounded to two decimals, with matching rank order. Baseline does not provide data.",
}


def main() -> None:
    records = json.loads(SOURCE.read_text(encoding="utf-8"))
    if len(records) != 10 or {row["cq_id"] for row in records} != set(REVIEW_NOTES):
        raise ValueError("Expected exactly the saved CQ1-CQ10 paired run.")

    for row in records:
        row["llm_only_correct"] = False
        row["grounded_correct"] = True
        row["llm_only_unsupported_claims"] = True
        row["grounded_unsupported_claims"] = False
        row["unsupported_claims"] = "Baseline is generic/out-of-scope; grounded factual claims are supported. Citation validity is tracked separately."
        row["review_notes"] = REVIEW_NOTES[row["cq_id"]]
        citations = set(re.findall(r"\[([^\[\]]+)\]", row["grounded_answer"] or ""))
        valid = citations.intersection(set(row["evidence_ids"]))
        row["grounded_cited_answer_rows"] = len(valid)
        row["answer_key_rows"] = len(row["expected_answer_rows"])
        row["grounded_answer_coverage"] = (
            round(len(valid) / len(row["expected_answer_rows"]), 4)
            if row["expected_answer_rows"] else 0.0
        )

    OUT.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    fields = ["run_timestamp_utc", "model", "cq_id", "question", "query_name", "expected_answer_rows", "route",
        "evidence_available", "evidence_ids", "baseline_answer", "grounded_answer", "grounded_citations_valid",
        "retrieval_truncated", "llm_only_correct", "grounded_correct", "unsupported_claims",
        "llm_only_unsupported_claims", "grounded_unsupported_claims", "grounded_cited_answer_rows",
        "answer_key_rows", "grounded_answer_coverage", "review_notes"]
    with CSV_OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in records:
            output = dict(row)
            output["evidence_ids"] = ";".join(row["evidence_ids"])
            output["expected_answer_rows"] = json.dumps(row["expected_answer_rows"], ensure_ascii=False)
            writer.writerow(output)
    baseline_correct = sum(bool(row["llm_only_correct"]) for row in records)
    grounded_correct = sum(bool(row["grounded_correct"]) for row in records)
    citations_valid = sum(bool(row["grounded_citations_valid"]) for row in records)
    coverage = sum(row["grounded_cited_answer_rows"] for row in records)
    expected = sum(row["answer_key_rows"] for row in records)
    lines = [
        "# Answer-key review: paired OpenAI run", "",
        f"- Model: `{records[0]['model']}`", f"- Run timestamp (UTC): `{records[0]['run_timestamp_utc']}`",
        f"- Review date: {date.today().isoformat()}", "",
        "## Rubric", "",
        "A response is **factually correct** when its stated corpus-specific values agree with the stored query answer rows. Accurate top-ranked subsets count as correct even when they omit lower-ranked rows; omissions are captured separately by answer-row coverage. A baseline that does not answer from the specified corpus is incorrect for this task. Unsupported-claim review flags claims that are outside the answer key or lack support in supplied context. Citation validity is measured independently against the evidence IDs actually supplied to the model.", "",
        "These labels were prepared by the coding assistant by comparing saved responses with the local query answer rows. They are not independent human annotations; the project team should confirm the labels before course submission. The ten-question sample is the original CQ1-CQ10 set, not a random benchmark.", "",
        "## Results", "",
        f"- LLM-only factual correctness: **{baseline_correct}/10 ({baseline_correct*10}%)**.",
        f"- KG-grounded factual correctness: **{grounded_correct}/10 ({grounded_correct*10}%)**.",
        f"- Grounded responses with valid evidence citations: **{citations_valid}/10 ({citations_valid*10}%)**.",
        f"- Cited answer rows with valid IDs: **{coverage}/{expected} ({coverage/expected:.1%})**.",
        "- Unsupported-claim flags: LLM-only **10/10**; grounded **0/10**. Citation integrity is scored separately; CQ7 has invalid evidence IDs.", "",
        "| CQ | Baseline | Grounded | Valid citations | Cited rows / answer rows | Review note |", "|---|---|---|---|---:|---|",
    ]
    for row in records:
        lines.append(
            f"| {row['cq_id']} | Incorrect | Correct | {'Valid' if row['grounded_citations_valid'] else 'Invalid'} | "
            f"{row['grounded_cited_answer_rows']}/{row['answer_key_rows']} | {row['review_notes']} |"
        )
    lines += [
        "", "## Interpretation", "",
        "On these ten questions, adding retrieved CricketKG evidence changed the responses from generic or out-of-scope baseline answers to factually correct corpus-specific answers. Grounded factual correctness does not imply completeness: CQ3-CQ5 and CQ8 provide accurate subsets. CQ7's numeric answer is correct but its citations do not identify the supplied evidence, so it fails the independent citation check. These results are descriptive for one model, one prompt setup, and this fixed question set; they do not establish general performance or causal superiority.", "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Reviewed {len(records)} responses; wrote {OUT} and {REPORT}")


if __name__ == "__main__":
    main()
