"""Select compact, source-backed explainability examples from executed M2 paths."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'reasoning'/'evaluation'/'representative_outputs.json'
OUT=ROOT/'reasoning'/'evaluation'/'explainability_cases.json'
DOC=ROOT/'docs'/'explainability_cases.md'
SELECTED=('MH-01','MH-03','MH-05')

def main():
    source=json.loads(SOURCE.read_text(encoding='utf-8'))
    examples={x['id']:x for x in source['examples']}
    cases=[]
    for case_id in SELECTED:
        item=examples[case_id]
        by_answer={}
        for path in item['complete_paths']:
            by_answer.setdefault(path['end']['label'],path)
        ordered_paths=[by_answer[label] for label in item['answer_entities']]
        cases.append({'id':case_id,'question':item['question'],'start_entity':item['start_entity'],
            'hop_count':item['hop_count'],'relationships_traversed':item['relationships_traversed'],
            'answer_entities':item['answer_entities'],'answer_count':item['answer_count'],
            'one_verified_path_per_answer':ordered_paths,'evaluation':item['evaluation'],
            'knowledge_status':item['knowledge_status'],'evidence_status':item['evidence_status'],
            'llm_generated_answer':None,'llm_answer_status':'Pending genuine model run and review; no generated answer is claimed.'})
    payload={'source_file':'reasoning/evaluation/representative_outputs.json','cases':cases}
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    lines=['# Explainability case studies','',
        'These cases are generated from the executed and oracle-checked multi-hop outputs. They report graph answers and paths only. The LLM answer field remains pending until the paired evaluation is run with a real configured model; no generated prose is fabricated.','']
    for case in cases:
        lines += [f"## {case['id']} — {case['question']}",'',
            f"- Starting entity: **{case['start_entity']}**",
            f"- Hops: **{case['hop_count']}**",
            f"- Verified unique answers ({case['answer_count']}): {', '.join(case['answer_entities'])}",
            f"- Oracle endpoint precision/recall: {case['evaluation']['endpoint_precision']:.3f}/{case['evaluation']['endpoint_recall']:.3f}",
            f"- Knowledge type: {case['knowledge_status']}",
            f"- Evidence: {case['evidence_status']}",
            '- LLM-generated answer: **pending real model evaluation**','']
        for answer,path in zip(case['answer_entities'],case['one_verified_path_per_answer']):
            lines += [f"### Supporting path to {answer}",'',f"- Relation status: `{path['relation_status']}`"]
            for n,edge in enumerate(path['edges'],1):
                lines.append(f"  {n}. `{edge['source']}` — `{edge['predicate']}` → `{edge['target']}` (`{edge['fact_status']}`)")
            if path['source_match_ids']: lines.append(f"- Source match IDs: {', '.join(path['source_match_ids'])}")
            if path['delivery_uris']: lines.append(f"- Delivery URIs: {', '.join(path['delivery_uris'])}")
            lines.append('')
    DOC.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'Wrote {len(cases)} explainability cases: {OUT} and {DOC}')

if __name__=='__main__': main()
