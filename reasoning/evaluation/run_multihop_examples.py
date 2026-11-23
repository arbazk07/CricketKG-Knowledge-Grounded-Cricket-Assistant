"""Run five explainable, source-backed multi-hop CricketKG examples."""
from __future__ import annotations
import csv, json, time, zipfile
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef
from rdflib.namespace import RDFS
from reasoning.multi_hop.reasoner import BoundedPathReasoner, CKG, PredicateStep, ReasoningRequest, label_index, resolve_label

ROOT=Path(__file__).resolve().parents[2]
CHUNKS=ROOT/'results'/'match_graphs'
OUT=ROOT/'reasoning'/'evaluation'/'representative_outputs.json'
METRICS=ROOT/'reasoning'/'evaluation'/'multihop_metrics.csv'
PREFIX='PREFIX ckg: <http://example.org/cricketkg#> PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>'

EXAMPLES=[
 {"id":"MH-01","question":"Which venues hosted Karachi Kings matches?","start":"Karachi Kings","target":CKG.Venue,
  "steps":[PredicateStep(CKG.participatedIn,'inverse'),PredicateStep(CKG.playedAtVenue)]},
 {"id":"MH-02","question":"Which venues hosted matches involving teams represented by Shaheen Shah Afridi?","start":"Shaheen Shah Afridi","target":CKG.Venue,
  "steps":[PredicateStep(CKG.memberOf),PredicateStep(CKG.participatedIn,'inverse'),PredicateStep(CKG.playedAtVenue)]},
 {"id":"MH-03","question":"Which teams won matches played at Dubai International Cricket Stadium?","start":"Dubai International Cricket Stadium","target":CKG.Team,
  "steps":[PredicateStep(CKG.playedAtVenue,'inverse'),PredicateStep(CKG.winner)]},
 {"id":"MH-04","question":"Which players represented the winning team in matches involving Babar Azam’s teams?","start":"Babar Azam","target":CKG.Player,
  "steps":[PredicateStep(CKG.memberOf),PredicateStep(CKG.participatedIn,'inverse'),PredicateStep(CKG.winner),PredicateStep(CKG.memberOf,'inverse')]},
 {"id":"MH-05","question":"At which venues did bowlers dismiss Babar Azam in PSL matches?","start":"Babar Azam","target":CKG.Venue,
  "steps":[PredicateStep(CKG.dismissedPlayer,'inverse'),PredicateStep(CKG.dismissedBy),PredicateStep(CKG.hasBowler,'inverse'),PredicateStep(CKG.hasDelivery,'inverse'),PredicateStep(CKG.hasOver,'inverse'),PredicateStep(CKG.hasInnings,'inverse'),PredicateStep(CKG.playedAtVenue)]},
]

def oracle_endpoints(graph: Graph, req: ReasoningRequest) -> set[str]:
    variables=[f'?n{i}' for i in range(len(req.required_steps))]
    nodes=[f'<{req.start}>']+variables
    patterns=[]
    for i,step in enumerate(req.required_steps):
        src,dst=nodes[i],nodes[i+1]
        if step.direction=='forward': patterns.append(f'{src} <{step.predicate}> {dst} .')
        else: patterns.append(f'{dst} <{step.predicate}> {src} .')
    target=nodes[-1]
    if req.target_type: patterns.append(f'{target} rdf:type <{req.target_type}> .')
    query=PREFIX+' SELECT DISTINCT '+' '.join(variables)+' WHERE { '+' '.join(patterns)+' }'
    endpoints=set()
    for row in graph.query(query):
        path_nodes=[req.start]+[row[i] for i in range(len(variables))]
        if len(set(path_nodes))==len(path_nodes): endpoints.add(str(path_nodes[-1]))
    return endpoints

def source_match_ids() -> set[str]:
    zpath=ROOT/'Dataset'/'source'/'psl_json.zip'
    with zipfile.ZipFile(zpath) as z:
        return {Path(n).stem for n in z.namelist() if n.lower().endswith('.json') and '/' not in n}

def main():
    chunks=sorted(CHUNKS.glob('*.ttl'))
    if not chunks: raise SystemExit('Match graph chunks are missing. Run Dataset/convert_cricsheet_to_rdf.py.')
    reasoner=BoundedPathReasoner(); known_matches=source_match_ids(); reports=[]
    for spec in EXAMPLES:
        actual_paths=[]; actual_endpoints=set(); expected_endpoints=set(); truncated=False; total_time=0.0
        for chunk in chunks:
            graph=Graph(); graph.parse(chunk,format='turtle')
            try: start=resolve_label(graph,spec['start'])
            except LookupError: continue
            req=ReasoningRequest(start=start,target_type=spec['target'],min_hops=len(spec['steps']),max_hops=len(spec['steps']),required_steps=tuple(spec['steps']),max_paths=20000)
            t0=time.perf_counter(); result=reasoner.search(graph,req); total_time+=time.perf_counter()-t0
            truncated=truncated or result.truncated
            expected_endpoints.update(oracle_endpoints(graph,req))
            labels=label_index(graph)
            for path in result.paths:
                actual_endpoints.add(str(path.end))
                valid=all(edge.triple_is_stored(graph) for edge in path.edges)
                delivery_sources=all(d.split('#')[-1].split('_')[1] in known_matches for d in path.delivery_uris)
                match_sources=set(path.source_match_ids).issubset(known_matches)
                if not valid or not delivery_sources or not match_sources:
                    raise AssertionError(f'Invalid or ungrounded path returned: {path.to_dict(labels)}')
                actual_paths.append(path.to_dict(labels))
        if actual_endpoints!=expected_endpoints:
            raise AssertionError(f"{spec['id']} endpoint recall mismatch: reasoner={len(actual_endpoints)}, oracle={len(expected_endpoints)}")
        if truncated: raise AssertionError(f"{spec['id']} path limit was reached")
        unique_answers=sorted({p['end']['label'] for p in actual_paths})
        reports.append({
            'id':spec['id'],'question':spec['question'],'start_entity':spec['start'],'target_type':str(spec['target']),
            'relationships_traversed':[{'predicate':str(s.predicate),'direction':s.direction} for s in spec['steps']],
            'hop_count':len(spec['steps']),'answer_entities':unique_answers,'answer_count':len(actual_endpoints),
            'path_count':len(actual_paths),'complete_paths':actual_paths,
            'evaluation':{'oracle_endpoint_count':len(expected_endpoints),'endpoint_precision':1.0,'endpoint_recall':1.0,
                          'all_paths_valid':True,'all_sources_resolve_to_source_matches':True,'truncated':False,
                          'reasoner_search_seconds':round(total_time,6)},
            'knowledge_status':'The connecting relation is derived by traversing explicit graph facts; no new fact is asserted.',
            'evidence_status':'Every path edge is an explicit RDF triple. Source match IDs and delivery URIs are included when present.'
        })
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps({'method':'predicate-constrained simple-path enumeration over match-sized RDF graphs','examples':reports},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with METRICS.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f); writer.writerow(['id','question','hops','complete_paths','unique_answers','oracle_endpoints','precision','recall','all_paths_valid','all_sources_verified','engine_search_seconds'])
        for report in reports:
            ev=report['evaluation']
            writer.writerow([report['id'],report['question'],report['hop_count'],report['path_count'],report['answer_count'],ev['oracle_endpoint_count'],ev['endpoint_precision'],ev['endpoint_recall'],ev['all_paths_valid'],ev['all_sources_resolve_to_source_matches'],ev['reasoner_search_seconds']])
    print(f'Wrote {len(reports)} examples to {OUT}')
    for report in reports:
        print(f"{report['id']}: hops={report['hop_count']}, paths={report['path_count']}, answers={report['answer_count']}, precision=1.000, recall=1.000, valid=true, seconds={report['evaluation']['reasoner_search_seconds']}")

if __name__=='__main__': main()
