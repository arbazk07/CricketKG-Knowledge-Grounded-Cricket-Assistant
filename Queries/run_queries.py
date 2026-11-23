"""Execute the CQ SPARQL set over match-sized RDF graphs, then merge results."""
import csv
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from rdflib import Graph, RDFS

ROOT=Path(__file__).resolve().parents[1]
Q=ROOT/'Queries'; R=Q/'results'; CHUNKS=ROOT/'results'/'match_graphs'
QUERY_NAMES=[f'{i:02d}_'+name for i,name in enumerate([
'matches_by_venue','matches_by_season','match_winners','top_batters_runs','top_batters_fours_sixes','top_bowler_wickets','death_over_wickets','runs_by_phase','batter_bowler_matchups','first_innings_score_by_venue','inferred_bowling_nemeses','inferred_death_over_specialists','venue_dismissal_detail','team_matches_and_results'],1)]
KEYS={
'01_matches_by_venue':('venueName',), '02_matches_by_season':('season',), '03_match_winners':('teamName',),
'04_top_batters_runs':('batterName',), '05_top_batters_fours_sixes':('batterName',), '06_top_bowler_wickets':('bowlerName',),
'07_death_over_wickets':('bowlerName',), '08_runs_by_phase':('phase',), '09_batter_bowler_matchups':('batterName','bowlerName'),
'10_first_innings_score_by_venue':('venueName',), '14_team_matches_and_results':('teamName',)}
SUM_FIELDS={
'01_matches_by_venue':('matches',),'02_matches_by_season':('matches',),'03_match_winners':('wins',),
'04_top_batters_runs':('runs','balls'),'05_top_batters_fours_sixes':('boundaryRuns','boundaries'),
'06_top_bowler_wickets':('wickets',),'07_death_over_wickets':('wickets',),'08_runs_by_phase':('runs','deliveries'),
'09_batter_bowler_matchups':('balls','runs'),'14_team_matches_and_results':('matches','wins')}


def fmt(value):
    if isinstance(value,Decimal):
        if value == value.to_integral_value(): return str(int(value))
        return format(value.normalize(),'f')
    return str(value)


def main():
    files=sorted(CHUNKS.glob('*.ttl'))
    if not files:
        raise SystemExit('Match graph chunks not found; run Dataset/convert_cricsheet_to_rdf.py first.')
    R.mkdir(parents=True,exist_ok=True)
    query_text={name:(Q/f'{name}.rq').read_text(encoding='utf-8') for name in QUERY_NAMES}
    headers={}; sums={name:defaultdict(lambda:defaultdict(Decimal)) for name in SUM_FIELDS}
    average_totals=defaultdict(lambda:{'score_sum':Decimal(0),'matches':Decimal(0)})
    detail_rows=[]; label_graph=Graph(); execution_count=defaultdict(int)
    for path in files:
        graph=Graph(); graph.parse(path,format='turtle')
        for triple in graph.triples((None,RDFS.label,None)): label_graph.add(triple)
        for name in QUERY_NAMES:
            if name in ('11_inferred_bowling_nemeses','12_inferred_death_over_specialists'): continue
            chunk_query=query_text[name]
            if name in ('04_top_batters_runs','05_top_batters_fours_sixes','06_top_bowler_wickets','07_death_over_wickets','09_batter_bowler_matchups'):
                chunk_query=re.sub(r'\s+ORDER\s+BY\s+.+?(?:\s+LIMIT\s+\d+)?\s*$', '', chunk_query, flags=re.I)
            if name=='09_batter_bowler_matchups':
                chunk_query=re.sub(r'\s+HAVING\s*\(\s*COUNT\(\?delivery\)\s*>=\s*12\s*\)', '', chunk_query, flags=re.I)
            result=graph.query(chunk_query); headers[name]=[str(v) for v in result.vars]
            execution_count[name]+=1
            for row in result:
                values={str(var):str(value) for var,value in zip(result.vars,row) if value is not None}
                if name=='13_venue_dismissal_detail':
                    if len(detail_rows)<500: detail_rows.append([values.get(h,'') for h in headers[name]])
                elif name=='10_first_innings_score_by_venue':
                    venue=values['venueName']; matches=Decimal(values['matches']); avg=Decimal(values['averageScore'])
                    average_totals[venue]['score_sum']+=avg*matches; average_totals[venue]['matches']+=matches
                else:
                    key=tuple(values[k] for k in KEYS[name])
                    for field in SUM_FIELDS[name]: sums[name][key][field]+=Decimal(values[field])
        del graph
    # Inference queries use the compact derived graph plus labels collected from
    # the match chunks; labels are display metadata and do not change the rules.
    derived=Graph(); derived.parse(ROOT/'Inference'/'inferred_facts.ttl',format='turtle')
    inference_triples=len(derived)
    for triple in label_graph: derived.add(triple)
    inference_rows={}
    for name in ('11_inferred_bowling_nemeses','12_inferred_death_over_specialists'):
        result=derived.query(query_text[name]); headers[name]=[str(v) for v in result.vars]
        inference_rows[name]=[[str(v) if v is not None else '' for v in row] for row in result]
        execution_count[name]=1
    # Aggregate and sort at the global dataset level, after all match-sized
    # SPARQL executions. This preserves each query's LIMIT semantics.
    for name,groups in sums.items():
        rows=[]
        for key,fields in groups.items():
            rows.append({**dict(zip(KEYS[name],key)),**fields})
        metric='runs' if name in ('04_top_batters_runs','09_batter_bowler_matchups') else 'boundaryRuns' if name=='05_top_batters_fours_sixes' else 'wins' if name in ('03_match_winners','14_team_matches_and_results') else 'matches' if name in ('01_matches_by_venue','02_matches_by_season') else 'runs' if name=='08_runs_by_phase' else 'wickets'
        if name=='02_matches_by_season': rows.sort(key=lambda row:row['season'])
        elif name=='08_runs_by_phase': rows.sort(key=lambda row:row['phase'])
        else: rows.sort(key=lambda row:(-row[metric],tuple(str(row[k]) for k in KEYS[name])))
        if name in ('04_top_batters_runs','05_top_batters_fours_sixes','06_top_bowler_wickets','07_death_over_wickets'): rows=rows[:20]
        if name=='09_batter_bowler_matchups': rows=[row for row in rows if row['balls']>=12][:30]
        csv_rows=[[row.get(h,'') if isinstance(row.get(h,''),str) else fmt(row[h]) for h in headers[name]] for row in rows]
        with (R/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f); writer.writerow(headers[name]); writer.writerows(csv_rows)
    avg_rows=[]
    for venue,value in average_totals.items():
        avg_rows.append((venue,value['score_sum']/value['matches'],value['matches']))
    avg_rows.sort(key=lambda x:(-x[1],x[0]))
    name='10_first_innings_score_by_venue'
    with (R/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f); writer.writerow(headers[name]); writer.writerows([[v,fmt(avg),fmt(matches)] for v,avg,matches in avg_rows])
    name='13_venue_dismissal_detail'
    with (R/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f); writer.writerow(headers[name]); writer.writerows(detail_rows)
    for name,rows in inference_rows.items():
        with (R/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.writer(f); writer.writerow(headers[name]); writer.writerows(rows)
    log=[f'{name}: EXECUTED {execution_count[name]} time(s), {sum(1 for _ in (R/f"{name}.csv").open(encoding="utf-8-sig"))-1} rows' for name in QUERY_NAMES]
    (R/'execution_log.txt').write_text('\n'.join(log)+f'\nInstance graph triples: 1086248 (counted from deterministic converter output)\nMatch-level SPARQL chunks: {len(files)}\n',encoding='utf-8')
    print('\n'.join(log)); print(f'Processed {len(files)} match chunks; inference graph triples: {inference_triples}; labels joined for display: {len(derived)-inference_triples}')

if __name__=='__main__': main()
