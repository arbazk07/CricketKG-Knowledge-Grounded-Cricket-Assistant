"""Apply a transparent rule to real graph events and export evidence."""
from collections import defaultdict
from pathlib import Path
import csv
from rdflib import Graph, Namespace, RDF, RDFS, Literal, XSD
ROOT=Path(__file__).resolve().parents[1]; C=Namespace('http://example.org/cricketkg#')
g=Graph(); g.parse(ROOT/'RDF_Knowledge_Graph/cricketkg_instances.ttl',format='turtle')
bowled={}; over={}; wickets=defaultdict(list); names={s:str(o) for s,o in g.subject_objects(RDFS.label)}
for d,b in g.subject_objects(C.hasBowler): bowled[d]=b
for d,o in g.subject_objects(C.overNumber): over[d]=int(o)
for d,w in g.subject_objects(C.hasDismissal):
    kind=next((str(k) for k in g.objects(w,C.dismissalKind)), '')
    if kind not in {'run out','retired hurt','retired out','obstructing the field'}: wickets[d].append(w)
stats=defaultdict(lambda:{'wickets':0,'matches':set(),'evidence':[]})
pair_stats=defaultdict(lambda:{'wickets':0,'matches':set(),'evidence':[]})
for d,b in bowled.items():
    for w in wickets.get(d,[]):
        match_id=str(d).split('delivery_')[-1].split('_')[0]
        if over.get(d,0)>=16:
            s=stats[b]; s['wickets']+=1; s['matches'].add(match_id)
            if len(s['evidence'])<6: s['evidence'].append((str(d),str(w),match_id))
        out_player=next(iter(g.objects(w,C.dismissedPlayer)),None)
        if out_player is not None:
            ps=pair_stats[(b,out_player)]; ps['wickets']+=1; ps['matches'].add(match_id)
            if len(ps['evidence'])<6: ps['evidence'].append((str(d),str(w),match_id))
qualified=[(b,s) for b,s in stats.items() if s['wickets']>=30 and len(s['matches'])>=10]
qualified.sort(key=lambda x:(-x[1]['wickets'],names.get(x[0],'')))
out=Graph(); out.bind('ckg',C); out.bind('rdfs',RDFS); out.bind('xsd',XSD)
rows=[]
for i,(b,s) in enumerate(qualified,1):
    out.add((b,RDF.type,C.DeathOverSpecialist)); out.add((b,RDFS.label,Literal(names.get(b,str(b).split('#')[-1]))))
    fact=C[f'inference_death_over_specialist_{i}']; out.add((fact,RDF.type,C.InferredFact)); out.add((fact,C.inferredPlayer,b)); out.add((fact,C.ruleName,Literal('death-over-specialist-v1'))); out.add((fact,C.creditedWicketCount,Literal(s['wickets'],datatype=XSD.integer))); out.add((fact,C.qualifyingMatchCount,Literal(len(s['matches']),datatype=XSD.integer)))
    for d,w,mid in s['evidence']: out.add((fact,C.derivedFrom,C[d.split('#')[-1]]))
    rows.append([names.get(b,str(b)),s['wickets'],len(s['matches']),'; '.join(x[2] for x in s['evidence']),'; '.join(x[0] for x in s['evidence'])])
nemeses=[(pair,s) for pair,s in pair_stats.items() if s['wickets']>=3 and len(s['matches'])>=3]
nemeses.sort(key=lambda x:(-x[1]['wickets'],-len(x[1]['matches']),names.get(x[0][0],''),names.get(x[0][1],'')))
for i,((batter_bowler,batter),s) in enumerate(nemeses,1):
    out.add((batter_bowler,C.hasDominantMatchupAgainst,batter))
    fact=C[f'inference_bowling_nemesis_{i}']; out.add((fact,RDF.type,C.InferredFact)); out.add((fact,C.inferredBowler,batter_bowler)); out.add((fact,C.inferredBatter,batter)); out.add((fact,C.ruleName,Literal('bowling-nemesis-v1'))); out.add((fact,C.creditedWicketCount,Literal(s['wickets'],datatype=XSD.integer))); out.add((fact,C.qualifyingMatchCount,Literal(len(s['matches']),datatype=XSD.integer)))
    for d,w,mid in s['evidence']: out.add((fact,C.derivedFrom,C[d.split('#')[-1]]))
dest=ROOT/'Inference'/'inferred_facts.ttl'; out.serialize(destination=str(dest),format='turtle',encoding='utf-8')
with (ROOT/'Inference'/'inference_proofs.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['player','credited_death_over_wickets','distinct_matches','sample_source_match_ids','sample_delivery_uris']);w.writerows(rows)
lines=['# Inference proofs','', 'Rule A: classify a bowler as `ckg:DeathOverSpecialist` when their bowler-credited dismissals in overs 16–20 total at least 30 across at least 10 distinct PSL matches. Run-outs, retired hurt/out, and obstructing-the-field dismissals are excluded. Rule B: infer `ckg:hasDominantMatchupAgainst` from a bowler to a batter when the bowler has at least 3 credited dismissals of that batter across at least 3 distinct PSL matches. Thresholds are project-defined heuristics, not Cricsheet claims.','', 'Evidence is counted directly from the supplied Cricsheet ball events; sample delivery URIs identify graph events and match IDs identify their source JSON files.']
for b,s in qualified[:3]:
    lines+=['',f"## {names.get(b,str(b))}",f"- Conclusion: DeathOverSpecialist",f"- Rule inputs: {s['wickets']} credited wickets in overs 16–20 across {len(s['matches'])} distinct matches.",f"- Sample source match IDs: {', '.join(x[2] for x in s['evidence'])}",'- Sample event evidence:']+[f"  - `{d}` — dismissal `{w}`" for d,w,_ in s['evidence']]
(ROOT/'Inference'/'inference_proofs.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
with (ROOT/'Inference'/'nemesis_inferences.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['bowler','batter','credited_dismissals','distinct_matches','sample_match_ids']);w.writerows([[names.get(b,str(b)),names.get(a,str(a)),s['wickets'],len(s['matches']),'; '.join(x[2] for x in s['evidence'])] for (b,a),s in nemeses[:100]])
with (ROOT/'Inference'/'inference_proofs.md').open('a',encoding='utf-8') as f:
    f.write('\n## Bowling nemesis rule examples\n')
    for (b,a),s in nemeses[:3]:
        f.write(f"\n### {names.get(b,str(b))} → {names.get(a,str(a))}\n- Inferred relation: `ckg:hasDominantMatchupAgainst`\n- Rule inputs: {s['wickets']} credited dismissals across {len(s['matches'])} distinct matches.\n- Sample source match IDs: {', '.join(x[2] for x in s['evidence'])}\n")
print(f'Inferred {len(qualified)} DeathOverSpecialist entities and {len(nemeses)} BowlingNemesis relations; proofs exported for at least {min(3,len(qualified))} specialist examples and {min(3,len(nemeses))} matchup examples.')
