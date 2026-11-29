"""Run a paired question-only vs KG-grounded answer comparison (requires local API key)."""
from __future__ import annotations
import csv, json, sys
import re
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from application.retrieval import CricketKGRetriever
from application.context_builder import build_context
from application.llm_client import AnswerClient

CASES=[
    ('CQ1','Which PSL venues have the most matches in this dataset?','01_matches_by_venue'),
    ('CQ2','How many PSL matches are available for each season?','02_matches_by_season'),
    ('CQ3','Which teams won the most matches?','03_match_winners'),
    ('CQ4','Which batters scored the most runs across the dataset?','04_top_batters_runs'),
    ('CQ5','Which batters scored the most runs from fours and sixes?','05_top_batters_fours_sixes'),
    ('CQ6',"Which bowlers qualify as death-over specialists under the project's explicit rule?",'12_inferred_death_over_specialists'),
    ('CQ7','How do runs and delivery counts compare across powerplay, middle, and death phases?','08_runs_by_phase'),
    ('CQ8','Which batter-bowler matchups have the highest run totals among pairs with at least 12 balls?','09_batter_bowler_matchups'),
    ('CQ9','Which dismissed batters, bowlers, venues, and source matches are linked by the same dismissal event?','13_venue_dismissal_detail'),
    ('CQ10','What is the average first-innings score at each venue?','10_first_innings_score_by_venue'),
]

def expected_rows(query_name):
    path=ROOT/'Queries'/'results'/f'{query_name}.csv'
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

OUTPUT_FIELDS=['run_timestamp_utc','model','cq_id','question','query_name','expected_answer_rows','route',
    'evidence_available','evidence_ids','baseline_answer','grounded_answer','grounded_citations_valid',
    'retrieval_truncated','llm_only_correct','grounded_correct','unsupported_claims',
    'llm_only_unsupported_claims','grounded_unsupported_claims','grounded_cited_answer_rows',
    'answer_key_rows','grounded_answer_coverage','review_notes']

def write_outputs(records, out, stem):
    out.mkdir(parents=True,exist_ok=True)
    (out/f'{stem}.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (out/f'{stem}.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=OUTPUT_FIELDS); writer.writeheader()
        for row in records:
            writer.writerow({**row,'evidence_ids':';'.join(row['evidence_ids']),
                'expected_answer_rows':json.dumps(row['expected_answer_rows'],ensure_ascii=False)})

def main():
    retriever=CricketKGRetriever()
    try:
        client=AnswerClient()
    except RuntimeError as exc:
        print(f'BLOCKED: {exc} No API calls were made.')
        return 2
    records=[]
    run_timestamp=datetime.now(timezone.utc).isoformat()
    for number,(cq_id,question,query_name) in enumerate(CASES,1):
        evidence=retriever.retrieve(question)
        if not evidence['evidence_available']:
            evidence=retriever._retrieve_query_rows(question,query_name,None)
        context=build_context(evidence) if evidence['evidence_available'] else None
        try:
            baseline_answer=client.answer(question,None)
            grounded=(client.answer(question,context) if context else None)
        except Exception as exc:
            if records:
                write_outputs(records,ROOT/'reasoning'/'evaluation','grounded_llm_comparison.partial')
                print('Saved completed question pairs to grounded_llm_comparison.partial.json/.csv.')
            error=str(exc).casefold()
            if client.provider=='gemini' and 'free tier is not available for this project' in error:
                print('STOPPED: Google rejected inference because this project is not eligible for the Gemini API free tier (403). This is a Google project/account eligibility issue, not a Python or key-format issue.')
                print('Google says creating another key in the same project will not fix it. Check the project status in AI Studio; use a project marked Free Tier if one is available, or enable billing for this project (paid usage may be charged).')
            else:
                print(f'STOPPED at {cq_id}: provider request failed with {type(exc).__name__}. No further API calls were made.')
            return 2
        allowed_ids={item['evidence_id'] for item in json.loads(context).get('evidence',[])} if context else set()
        cited=set(re.findall(r'\[([^\[\]]+)\]',grounded or ''))
        records.append({'run_timestamp_utc':run_timestamp,'model':client.model,'cq_id':cq_id,'question':question,'query_name':query_name,'expected_answer_rows':expected_rows(query_name),
            'route':evidence.get('route'),
            'evidence_ids':[x['evidence_id'] for x in evidence.get('evidence',[])],
            'evidence_available':evidence['evidence_available'],'baseline_answer':baseline_answer,
            'grounded_answer':grounded,'grounded_citations_valid':bool(cited) and cited.issubset(allowed_ids),
            'retrieval_truncated':evidence.get('truncated',False),'llm_only_correct':None,'grounded_correct':None,
            'unsupported_claims':'','llm_only_unsupported_claims':None,'grounded_unsupported_claims':None,
            'grounded_cited_answer_rows':None,'answer_key_rows':None,'grounded_answer_coverage':None,
            'review_notes':'Pending human review against expected_answer_rows.'})
        print(f"{number}/{len(CASES)} complete ({len(evidence.get('evidence',[]))} evidence items)",flush=True)
        write_outputs(records,ROOT/'reasoning'/'evaluation','grounded_llm_comparison.partial')
    out=ROOT/'reasoning'/'evaluation'; out.mkdir(parents=True,exist_ok=True)
    write_outputs(records,out,'grounded_llm_comparison')
    reviewed=all(row['llm_only_correct'] is not None and row['grounded_correct'] is not None for row in records)
    if reviewed:
        for field in ('llm_only_correct','grounded_correct'):
            hits=sum(bool(row[field]) for row in records)
            print(f'{field}: {hits}/10 ({hits*10}%)')
    else:
        print('Accuracy is intentionally not reported: actual responses require human correctness/unsupported-claim review.')
    print(f"Wrote paired comparison to {out}")
    return 0

if __name__=='__main__': raise SystemExit(main())
