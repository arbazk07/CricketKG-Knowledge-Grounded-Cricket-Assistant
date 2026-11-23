"""Verify saved multi-hop paths against the RDF chunks and raw Cricsheet JSON."""
from __future__ import annotations
import json, zipfile
from collections import defaultdict
from pathlib import Path
from rdflib import Graph, URIRef

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/'reasoning'/'evaluation'/'representative_outputs.json'
CHUNKS=ROOT/'results'/'match_graphs'


def main():
    report=json.loads(OUTPUT.read_text(encoding='utf-8'))
    known={}
    with zipfile.ZipFile(ROOT/'Dataset'/'source'/'psl_json.zip') as z:
        for name in z.namelist():
            if not name.lower().endswith('.json') or '/' in name: continue
            mid=Path(name).stem; deliveries=set(); data=json.loads(z.read(name))
            for ix,innings in enumerate(data.get('innings',[]),1):
                for over_data in innings.get('overs',[]):
                    over=int(over_data.get('over',0))+1
                    for ball,_delivery in enumerate(over_data.get('deliveries',[]),1):
                        deliveries.add(f'http://example.org/cricketkg#delivery_{mid}_{ix}_{over}_{ball}')
            known[mid]=deliveries
    by_match=defaultdict(list)
    path_count=0
    for example in report['examples']:
        for path in example['complete_paths']:
            path_count+=1
            match_ids=path['source_match_ids']
            if not match_ids or not set(match_ids).issubset(known): raise AssertionError('Path has an unknown source match ID')
            for delivery in path['delivery_uris']:
                if not any(delivery in known[mid] for mid in match_ids): raise AssertionError(f'Delivery URI not in source match JSON: {delivery}')
            for mid in match_ids: by_match[mid].append(path)
    graphs={}
    for mid,paths in by_match.items():
        graph=Graph(); graph.parse(CHUNKS/f'{mid}.ttl',format='turtle'); graphs[mid]=graph
        for path in paths:
            for edge in path['edges']:
                subject,predicate,obj=edge['stored_triple']
                if (URIRef(subject),URIRef(predicate),URIRef(obj)) not in graph:
                    raise AssertionError(f"Path evidence edge absent from match graph {mid}: {edge['stored_triple']}")
    print(f'PASS: {path_count} saved paths have valid explicit RDF edges, source match IDs, and delivery URIs found in the original Cricsheet JSON.')

if __name__=='__main__': main()
