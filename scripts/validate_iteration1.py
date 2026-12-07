"""Validate the Iteration 1 source, chunks, inference, and query outputs."""
from __future__ import annotations
import csv, hashlib, io, json, subprocess, zipfile
from collections import Counter
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
from rdflib.compare import isomorphic

ROOT=Path(__file__).resolve().parents[1]
CKG=Namespace('http://example.org/cricketkg#')
RDF_NS='http://www.w3.org/1999/02/22-rdf-syntax-ns#'
RDFS_NS='http://www.w3.org/2000/01/rdf-schema#'
XSD_NS='http://www.w3.org/2001/XMLSchema#'
OWL_NS='http://www.w3.org/2002/07/owl#'
EXPECTED={'matches':357,'deliveries':83799,'triples':1086248,'ontology_triples':157,'classes':19,'inferred_triples':1155}

def fail(message): raise AssertionError(message)
def check(ok,message):
    if not ok: fail(message)

def csv_rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.reader(f))

def main():
    archive=ROOT/'Dataset'/'source'/'psl_json.zip'
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None,'ZIP CRC integrity check failed')
        names=sorted(n for n in z.namelist() if n.lower().endswith('.json') and '/' not in n)
        check('README.txt' in z.namelist() and 'LICENSE.txt' in z.namelist(),'Source README/license missing from archive')
        deliveries=0
        source_ids=set()
        for name in names:
            data=json.loads(z.read(name)); source_ids.add(Path(name).stem)
            deliveries+=sum(len(over.get('deliveries',[])) for inn in data.get('innings',[]) for over in inn.get('overs',[]))
    check(len(names)==EXPECTED['matches'],f'Expected 357 match JSON files, got {len(names)}')
    check(deliveries==EXPECTED['deliveries'],f'Expected 83,799 deliveries, got {deliveries}')
    source_hash=hashlib.sha256(archive.read_bytes()).hexdigest()
    check(source_hash=='59222dd5bec34d7a1d4510f49bbfad3a98bed21582865afe061c91defeeabef0','Source archive SHA-256 differs from preserved manifest')

    ontology=Graph(); ontology.parse(ROOT/'Ontology'/'cricketkg_ontology.ttl',format='turtle')
    classes=set(ontology.subjects(RDF.type,OWL.Class))
    check(len(ontology)==EXPECTED['ontology_triples'],f'Ontology triples changed: {len(ontology)}')
    check(len(classes)==EXPECTED['classes'],f'Ontology class count changed: {len(classes)}')
    check(any(True for _ in ontology.triples((None,RDFS.subClassOf,None))),'Ontology lacks subclass axioms')
    check(any(True for _ in ontology.triples((None,RDF.type,OWL.SymmetricProperty))),'Ontology lacks symmetric property assertion')
    declared=set(ontology.subjects(RDF.type,OWL.ObjectProperty))|set(ontology.subjects(RDF.type,OWL.DatatypeProperty))
    for graph_path in [ROOT/'RDF_Knowledge_Graph'/'cricketkg_instances.ttl', ROOT/'Inference'/'inferred_facts.ttl']:
        graph=Graph(); graph.parse(graph_path,format='turtle')
        used={p for p in graph.predicates() if str(p).startswith(str(CKG))}
        check(not (used-declared),f'Undeclared CricketKG properties in {graph_path.name}: {sorted(map(str,used-declared))}')

    chunks=sorted((ROOT/'results'/'match_graphs').glob('*.ttl'))
    check(len(chunks)==EXPECTED['matches'],f'Expected 357 match chunks, got {len(chunks)}')
    match_count=delivery_count=0; seen_ids=set()
    event_query=(ROOT/'Queries'/'15_credited_dismissals_with_provenance.rq').read_text(encoding='utf-8')
    event_query_checked=False
    allowed=(str(CKG),RDF_NS,RDFS_NS,XSD_NS,OWL_NS)
    for path in chunks:
        g=Graph(); g.parse(path,format='turtle')
        if not event_query_checked:
            event_rows=list(g.query(event_query))
            if event_rows:
                check(all(str(row[3]) not in {'run out','retired hurt','retired out','obstructing the field'} for row in event_rows),'Q15 returned a non-bowler-credited dismissal')
                event_query_checked=True
        ids={str(v) for v in g.objects(None,CKG.sourceMatchId)}
        check(ids=={path.stem},f'Match ID mismatch in {path.name}: {ids}')
        check(path.stem in source_ids,f'Chunk has no source JSON: {path.stem}')
        matches=set(g.subjects(RDF.type,CKG.Match)); match_count+=len(matches)
        delivery_count+=sum(1 for _ in g.subjects(RDF.type,CKG.Delivery))
        for term in (list(g.subjects())+list(g.predicates())+list(g.objects())):
            if isinstance(term,URIRef): check(str(term).startswith(allowed),f'Unexpected URI namespace in {path.name}: {term}')
        for d in g.subjects(RDF.type,CKG.Delivery):
            check(any(g.predicate_objects(d)),'Unreachable delivery node')
            check(any(g.objects(d,CKG.hasStriker)) and any(g.objects(d,CKG.hasBowler)),'Delivery missing batter/bowler link')
        for d,w in g.subject_objects(CKG.hasDismissal):
            check((w,RDF.type,CKG.Dismissal) in g,'Dismissal link target is not a Dismissal')
            check(any(g.objects(w,CKG.dismissedPlayer)) and any(g.objects(w,CKG.dismissedBy)),'Dismissal lacks batter or bowler')
    check(match_count==EXPECTED['matches'],f'Chunked match instances: {match_count}')
    check(delivery_count==EXPECTED['deliveries'],f'Chunked delivery instances: {delivery_count}')
    check(event_query_checked,'Q15 event-correct dismissal query returned no results on any match graph')
    combined=ROOT/'RDF_Knowledge_Graph'/'cricketkg_instances.ttl'
    line_triples=sum(1 for line in combined.open(encoding='utf-8') if line.strip() and not line.lstrip().startswith(('@','#')))
    check(line_triples==EXPECTED['triples'],f'Combined RDF statement lines: {line_triples}')

    inferred=Graph(); inferred.parse(ROOT/'Inference'/'inferred_facts.ttl',format='turtle')
    check(len(inferred)==EXPECTED['inferred_triples'],f'Inferred graph triple count: {len(inferred)}')
    old_inf=subprocess.check_output(['git','show','iteration-1-submission:Inference/inferred_facts.ttl'],cwd=ROOT)
    prior=Graph(); prior.parse(data=old_inf.decode('utf-8-sig'),format='turtle')
    check(len(prior)==len(inferred) and isomorphic(inferred,prior),'Regenerated inference graph differs from tagged Iteration 1 facts')

    query_dir=ROOT/'Queries'; result_dir=query_dir/'results'
    qfiles=sorted(q for q in query_dir.glob('*.rq') if not q.name.startswith('15_'))
    check(len(qfiles)==14,f'Expected 14 SPARQL query files, found {len(qfiles)}')
    log=(result_dir/'execution_log.txt').read_text(encoding='utf-8')
    for q in qfiles:
        check(f'{q.stem}: EXECUTED' in log,f'Query execution not recorded: {q.stem}')
        current=csv_rows(result_dir/f'{q.stem}.csv')
        old_bytes=subprocess.check_output(['git','show',f'iteration-1-submission:Queries/results/{q.stem}.csv'],cwd=ROOT)
        old=list(csv.reader(io.StringIO(old_bytes.decode('utf-8-sig'))))
        check(current and current[0]==old[0],f'CSV header changed: {q.stem}')
        check(Counter(map(tuple,current[1:]))==Counter(map(tuple,old[1:])),f'Query rows differ from tagged Iteration 1 output: {q.stem}')
    print('PASS: source archive CRC, license files, SHA-256, match and delivery counts')
    print('PASS: ontology parse and counts; 357 match chunks and URI/delivery/dismissal integrity')
    print(f'PASS: combined instance statement count {line_triples}; inference graph isomorphic to tagged output ({len(inferred)} triples)')
    print('PASS: all 14 original SPARQL exports exactly match the tagged Iteration 1 CSV rows')
    print('PASS: Q15 event-correct dismissal query returns only bowler-credited dismissal records')

if __name__=='__main__': main()
