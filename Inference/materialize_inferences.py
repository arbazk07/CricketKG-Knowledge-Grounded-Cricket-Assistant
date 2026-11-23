"""Apply transparent threshold rules by match to keep peak memory bounded."""
from collections import defaultdict
from pathlib import Path
import csv
from rdflib import Graph, Namespace, RDF, RDFS, Literal, XSD

ROOT=Path(__file__).resolve().parents[1]
C=Namespace('http://example.org/cricketkg#')
CHUNKS=ROOT/'results'/'match_graphs'


def main():
    files=sorted(CHUNKS.glob('*.ttl'))
    if not files:
        raise SystemExit('Match graph chunks not found; run Dataset/convert_cricsheet_to_rdf.py first.')
    names={}
    stats=defaultdict(lambda:{'wickets':0,'matches':set(),'evidence':[]})
    pair_stats=defaultdict(lambda:{'wickets':0,'matches':set(),'evidence':[]})
    excluded={'run out','retired hurt','retired out','obstructing the field'}
    for path in files:
        g=Graph(); g.parse(path,format='turtle')
        for s,o in g.subject_objects(RDFS.label): names[s]=str(o)
        bowled=dict(g.subject_objects(C.hasBowler))
        over={d:int(o) for d,o in g.subject_objects(C.overNumber)}
        wickets=defaultdict(list)
        for d,w in g.subject_objects(C.hasDismissal):
            kind=next((str(k) for k in g.objects(w,C.dismissalKind)), '')
            if kind not in excluded: wickets[d].append(w)
        for d,b in bowled.items():
            match_id=str(d).split('delivery_')[-1].split('_')[0]
            for w in wickets.get(d,[]):
                if over.get(d,0)>=16:
                    item=stats[b]; item['wickets']+=1; item['matches'].add(match_id)
                    if len(item['evidence'])<6: item['evidence'].append((str(d),str(w),match_id))
                batter=next(iter(g.objects(w,C.dismissedPlayer)),None)
                if batter is not None:
                    item=pair_stats[(b,batter)]; item['wickets']+=1; item['matches'].add(match_id)
                    if len(item['evidence'])<6: item['evidence'].append((str(d),str(w),match_id))
    qualified=[(b,s) for b,s in stats.items() if s['wickets']>=30 and len(s['matches'])>=10]
    qualified.sort(key=lambda x:(-x[1]['wickets'],names.get(x[0],'')))
    nemeses=[(pair,s) for pair,s in pair_stats.items() if s['wickets']>=3 and len(s['matches'])>=3]
    nemeses.sort(key=lambda x:(-x[1]['wickets'],-len(x[1]['matches']),names.get(x[0][0],''),names.get(x[0][1],'')))
    out=Graph(); out.bind('ckg',C); out.bind('rdfs',RDFS); out.bind('xsd',XSD)
    rows=[]
    for i,(b,s) in enumerate(qualified,1):
        out.add((b,RDF.type,C.DeathOverSpecialist))
        out.add((b,RDFS.label,Literal(names.get(b,str(b).split('#')[-1]))))
        fact=C[f'inference_death_over_specialist_{i}']
        out.add((fact,RDF.type,C.InferredFact)); out.add((fact,C.inferredPlayer,b))
        out.add((fact,C.ruleName,Literal('death-over-specialist-v1')))
        out.add((fact,C.creditedWicketCount,Literal(s['wickets'],datatype=XSD.integer)))
        out.add((fact,C.qualifyingMatchCount,Literal(len(s['matches']),datatype=XSD.integer)))
        for d,w,mid in s['evidence']: out.add((fact,C.derivedFrom,C[d.split('#')[-1]]))
        rows.append([names.get(b,str(b)),s['wickets'],len(s['matches']),'; '.join(x[2] for x in s['evidence']),'; '.join(x[0] for x in s['evidence'])])
    for i,((b,batter),s) in enumerate(nemeses,1):
        out.add((b,C.hasDominantMatchupAgainst,batter))
        fact=C[f'inference_bowling_nemesis_{i}']
        out.add((fact,RDF.type,C.InferredFact)); out.add((fact,C.inferredBowler,b)); out.add((fact,C.inferredBatter,batter))
        out.add((fact,C.ruleName,Literal('bowling-nemesis-v1')))
        out.add((fact,C.creditedWicketCount,Literal(s['wickets'],datatype=XSD.integer)))
        out.add((fact,C.qualifyingMatchCount,Literal(len(s['matches']),datatype=XSD.integer)))
        for d,w,mid in s['evidence']: out.add((fact,C.derivedFrom,C[d.split('#')[-1]]))
    dest=ROOT/'Inference'/'inferred_facts.ttl'; out.serialize(destination=str(dest),format='turtle',encoding='utf-8')
    with (ROOT/'Inference'/'inference_proofs.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f); writer.writerow(['player','credited_death_over_wickets','distinct_matches','sample_source_match_ids','sample_delivery_uris']); writer.writerows(rows)
    with (ROOT/'Inference'/'nemesis_inferences.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f); writer.writerow(['bowler','batter','credited_dismissals','distinct_matches','sample_match_ids'])
        writer.writerows([[names.get(b,str(b)),names.get(a,str(a)),s['wickets'],len(s['matches']),'; '.join(x[2] for x in s['evidence'])] for (b,a),s in nemeses[:100]])
    lines=['# Inference proofs','', 'Rule A: classify a bowler as `ckg:DeathOverSpecialist` when their bowler-credited dismissals in overs 16–20 total at least 30 across at least 10 distinct PSL matches. Run-outs, retired hurt/out, and obstructing-the-field dismissals are excluded. Rule B: infer `ckg:hasDominantMatchupAgainst` from a bowler to a batter when the bowler has at least 3 credited dismissals of that batter across at least 3 distinct PSL matches. Thresholds are project-defined heuristics, not Cricsheet claims.','', 'Evidence is counted from the match-level RDF graphs generated from Cricsheet ball events; sample delivery URIs identify graph events and match IDs identify their source JSON files.']
    for b,s in qualified[:3]:
        lines+=['',f"## {names.get(b,str(b))}", '- Conclusion: DeathOverSpecialist',f"- Rule inputs: {s['wickets']} credited wickets in overs 16–20 across {len(s['matches'])} distinct matches.",f"- Sample source match IDs: {', '.join(x[2] for x in s['evidence'])}",'- Sample event evidence:']+[f"  - `{d}` — dismissal `{w}`" for d,w,_ in s['evidence']]
    lines+=['','## Bowling nemesis rule examples']
    for (b,a),s in nemeses[:3]:
        lines+=['',f"### {names.get(b,str(b))} → {names.get(a,str(a))}", '- Inferred relation: `ckg:hasDominantMatchupAgainst`',f"- Rule inputs: {s['wickets']} credited dismissals across {len(s['matches'])} distinct matches.",f"- Sample source match IDs: {', '.join(x[2] for x in s['evidence'])}"]
    (ROOT/'Inference'/'inference_proofs.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'Processed {len(files)} match graphs; inferred {len(qualified)} DeathOverSpecialist entities and {len(nemeses)} repeated-dismissal relations; output triples: {len(out)}.')

if __name__=='__main__': main()
