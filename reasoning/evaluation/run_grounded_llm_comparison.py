"""Run a paired question-only vs KG-grounded answer comparison (requires local API key)."""
from __future__ import annotations
import csv, json, os, sys
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from application.retrieval import CricketKGRetriever
from application.context_builder import build_context
from application.llm_client import OpenAIAnswerClient

QUESTIONS=[
    'Which venues hosted Karachi Kings matches?',
    'Which team won the most matches?',
    'Who were the top batters by runs?',
    'Who hit the most fours and sixes?',
    'What were average first innings scores by venue?',
    'Which bowlers were death over specialists?',
    'Which batter-bowler matchups were most dominant?',
    'How many runs were scored by phase?',
    'Which bowling nemeses had repeated dismissals?',
    'At which venues were Babar Azam dismissed?',
]

def main():
    if not os.getenv('OPENAI_API_KEY'):
        print('BLOCKED: set OPENAI_API_KEY in the local environment; no API calls were made.')
        return 2
    retriever=CricketKGRetriever(); client=OpenAIAnswerClient(); records=[]
    from openai import OpenAI
    baseline=OpenAI()
    for number,question in enumerate(QUESTIONS,1):
        evidence=retriever.retrieve(question)
        context=build_context(evidence) if evidence['evidence_available'] else None
        base_response=baseline.responses.create(model=client.model,instructions='Answer the question concisely.',input=question,max_output_tokens=700)
        grounded=(client.answer(question,context) if context else None)
        allowed_ids={item['evidence_id'] for item in json.loads(context).get('evidence',[])} if context else set()
        cited=set(re.findall(r'\[([^\[\]]+)\]',grounded or ''))
        records.append({'id':f'LLM-{number:02d}','question':question,'route':evidence.get('route'),
            'evidence_ids':[x['evidence_id'] for x in evidence.get('evidence',[])],
            'evidence_available':evidence['evidence_available'],'baseline_answer':base_response.output_text.strip(),
            'grounded_answer':grounded,'grounded_citations_valid':bool(cited) and cited.issubset(allowed_ids),
            'retrieval_truncated':evidence.get('truncated',False)})
        print(f"{number}/{len(QUESTIONS)} complete ({len(evidence.get('evidence',[]))} evidence items)",flush=True)
    out=ROOT/'reasoning'/'evaluation'; out.mkdir(parents=True,exist_ok=True)
    (out/'grounded_llm_comparison.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (out/'grounded_llm_comparison.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['id','question','route','evidence_available','evidence_ids','baseline_answer','grounded_answer','grounded_citations_valid','retrieval_truncated']
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for row in records: writer.writerow({**row,'evidence_ids':';'.join(row['evidence_ids'])})
    print(f"Wrote paired comparison to {out}")
    return 0

if __name__=='__main__': raise SystemExit(main())
