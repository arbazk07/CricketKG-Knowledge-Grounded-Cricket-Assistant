"""Question routing and graph-backed evidence retrieval for CricketKG."""
from __future__ import annotations
import csv, json, re
from dataclasses import replace
from pathlib import Path
from typing import Any
from rdflib import Graph, URIRef

from reasoning.multi_hop.reasoner import BoundedPathReasoner, find_mentioned_entity, request_from_question

ROOT=Path(__file__).resolve().parents[1]
INDEX=ROOT/'results'/'entity_chunk_index.json'
QUERY_DIR=ROOT/'Queries'
RESULT_DIR=QUERY_DIR/'results'

def route_materialized_query(question: str) -> str | None:
    q=re.sub(r'[-–—]+',' ',question.casefold())
    if any(x in q for x in ('nemesis','dominant matchup','repeated dismissal')): return '11_inferred_bowling_nemeses'
    if 'death over' in q and any(x in q for x in ('specialist','bowler','who')): return '12_inferred_death_over_specialists'
    if any(x in q for x in ('dismiss','dismissal','dismissed')): return '13_venue_dismissal_detail'
    if any(x in q for x in ('matchup','match-up','batter-bowler','against a batter')): return '09_batter_bowler_matchups'
    if any(x in q for x in ('four','fours','six','sixes','boundary')): return '05_top_batters_fours_sixes'
    if any(x in q for x in ('phase','powerplay','middle overs','death overs')): return '08_runs_by_phase'
    if any(x in q for x in ('average score','first innings score','first-innings score','average first innings')): return '10_first_innings_score_by_venue'
    if 'season' in q: return '02_matches_by_season'
    if any(x in q for x in ('winner','won','wins','victories')): return '03_match_winners'
    if any(x in q for x in ('team appearance','team matches','matches and wins','played the most matches')): return '14_team_matches_and_results'
    if 'venue' in q: return '01_matches_by_venue'
    if any(x in q for x in ('batter','runs','top scorer','most scored')): return '04_top_batters_runs'
    return None

class CricketKGRetriever:
    def __init__(self, index_path: Path=INDEX, max_paths: int=40, max_rows: int=12):
        if not index_path.exists():
            raise FileNotFoundError(f'Entity index missing: run `python scripts/build_entity_index.py` first ({index_path})')
        self.index_path=index_path
        self.index=json.loads(index_path.read_text(encoding='utf-8'))
        self.max_paths=max_paths; self.max_rows=max_rows
        self.reasoner=BoundedPathReasoner()

    def _mentioned_label(self, question: str) -> str | None:
        # Only narrow materialized result tables by proper domain entities. Generic
        # labels such as Powerplay or Death can otherwise accidentally filter rows.
        eligible=[]
        for entities in self.index.values():
            for value in entities.values():
                if set(value.get('types',())) & {'Player','Batter','Bowler','Team','Venue'}:
                    eligible.append(value['label'])
        try:
            return find_mentioned_entity(question,eligible)
        except (LookupError,ValueError):
            return None

    def _all_labels(self):
        return [value['label'] for entities in self.index.values() for value in entities.values()]

    def retrieve(self, question: str) -> dict[str,Any]:
        question=question.strip()
        if not question: return self._empty(question,'empty_question')
        try: label=self._mentioned_label(question)
        except (LookupError,ValueError): label=None
        if label and any(term in question.casefold() for term in ('venue','dismiss','dismissal','dismissed','represented','represent','opponent','winner','winning team')):
            result=self._retrieve_paths(question,label)
            if result['evidence']: return result
        query_name=route_materialized_query(question)
        if query_name: return self._retrieve_query_rows(question,query_name,label)
        return self._empty(question,'unsupported_question_or_no_graph_route')

    def _retrieve_paths(self, question: str, label: str) -> dict[str,Any]:
        entities=self.index.get(label.casefold(),{})
        paths=[]; truncated=False; route='multi_hop_path_search'
        for uri,metadata in entities.items():
            for filename in metadata['chunks']:
                graph=Graph(); graph.parse(ROOT/'results'/'match_graphs'/filename,format='turtle')
                try: request=request_from_question(graph,question,max_hops=7)
                except (LookupError,ValueError): continue
                if str(request.start)!=uri: continue
                request=replace(request,max_paths=self.max_paths)
                outcome=self.reasoner.search(graph,request); truncated=truncated or outcome.truncated
                from reasoning.multi_hop.reasoner import label_index
                labels=label_index(graph)
                for path in outcome.paths:
                    if len(paths)>=self.max_paths:
                        truncated=True; break
                    proof=path.to_dict(labels)
                    proof['evidence_id']=f'E{len(paths)+1:04d}'
                    paths.append({'evidence_id':proof['evidence_id'],'kind':'explicit_path','path':proof,
                                  'source_query':None,'source_match_ids':proof['source_match_ids'],
                                  'delivery_uris':proof['delivery_uris']})
            if len(paths)>=self.max_paths: break
        return {'question':question,'route':route,'mentioned_entity':label,'evidence':paths,
                'evidence_available':bool(paths),'truncated':truncated,
                'retrieval_note':'Every path edge is an explicit graph triple; the multi-hop connection is derived by traversal.'}

    def _retrieve_query_rows(self, question: str, query_name: str, entity_label: str | None) -> dict[str,Any]:
        path=RESULT_DIR/f'{query_name}.csv'
        if not path.exists(): return self._empty(question,'query_result_not_found',query_name)
        with path.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
        if entity_label:
            rows=[row for row in rows if any(entity_label.casefold() in value.casefold() for value in row.values())]
        rows=rows[:self.max_rows]
        evidence=[]
        for n,row in enumerate(rows,1):
            evidence.append({'evidence_id':f'{query_name}-R{n:03d}','kind':'materialized_sparql_result',
                             'query_file':str((QUERY_DIR/f'{query_name}.rq').relative_to(ROOT)),
                             'result_file':str(path.relative_to(ROOT)),'row':row,
                             'fact_status':'SPARQL result generated from the CricketKG graph'})
        return {'question':question,'route':query_name,'mentioned_entity':entity_label,'evidence':evidence,
                'evidence_available':bool(evidence),'truncated':len(rows)>=self.max_rows,
                'retrieval_note':'Rows are the project SPARQL query output; see the linked query and result CSV for graph provenance.'}

    @staticmethod
    def _empty(question: str, reason: str, route: str | None=None) -> dict[str,Any]:
        return {'question':question,'route':route,'evidence':[],'evidence_available':False,
                'truncated':False,'reason':reason,'retrieval_note':'No supporting CricketKG evidence was found.'}
