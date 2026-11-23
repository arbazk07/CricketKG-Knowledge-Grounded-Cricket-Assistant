"""Generate and execute the Iteration 1 SPARQL query set against the RDF graph."""
import csv
from pathlib import Path
from rdflib import Graph

ROOT=Path(__file__).resolve().parents[1]
G=Graph(); G.parse(ROOT/'RDF_Knowledge_Graph/cricketkg_instances.ttl',format='turtle')
G.parse(ROOT/'Inference/inferred_facts.ttl',format='turtle')
Q=ROOT/'Queries'; R=Q/'results'; R.mkdir(parents=True,exist_ok=True)
P='''PREFIX ckg: <http://example.org/cricketkg#>\nPREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n'''
queries=[
('01_matches_by_venue',P+'''SELECT ?venueName (COUNT(DISTINCT ?match) AS ?matches) WHERE {?match a ckg:Match; ckg:playedAtVenue ?venue. ?venue rdfs:label ?venueName.} GROUP BY ?venueName ORDER BY DESC(?matches)'''),
('02_matches_by_season',P+'''SELECT ?season (COUNT(?match) AS ?matches) WHERE {?match a ckg:Match; ckg:season ?season.} GROUP BY ?season ORDER BY ?season'''),
('03_match_winners',P+'''SELECT ?teamName (COUNT(?match) AS ?wins) WHERE {?match ckg:winner ?team. ?team rdfs:label ?teamName.} GROUP BY ?teamName ORDER BY DESC(?wins)'''),
('04_top_batters_runs',P+'''SELECT ?batterName (SUM(?runs) AS ?runs) (COUNT(?delivery) AS ?balls) WHERE {?delivery ckg:hasStriker ?batter; ckg:runsOffBat ?runs. ?batter rdfs:label ?batterName.} GROUP BY ?batterName ORDER BY DESC(?runs) LIMIT 20'''),
('05_top_batters_fours_sixes',P+'''SELECT ?batterName (SUM(?runs) AS ?boundaryRuns) (COUNT(?delivery) AS ?boundaries) WHERE {?delivery ckg:hasStriker ?batter; ckg:runsOffBat ?runs. FILTER(?runs=4 || ?runs=6) ?batter rdfs:label ?batterName.} GROUP BY ?batterName ORDER BY DESC(?boundaryRuns) LIMIT 20'''),
('06_top_bowler_wickets',P+'''SELECT ?bowlerName (COUNT(?wicket) AS ?wickets) WHERE {?delivery ckg:hasBowler ?bowler; ckg:hasDismissal ?wicket. ?wicket ckg:dismissalKind ?kind. FILTER(?kind NOT IN ("run out","retired hurt","retired out","obstructing the field")) ?bowler rdfs:label ?bowlerName.} GROUP BY ?bowlerName ORDER BY DESC(?wickets) LIMIT 20'''),
('07_death_over_wickets',P+'''SELECT ?bowlerName (COUNT(?wicket) AS ?wickets) WHERE {?delivery ckg:hasBowler ?bowler; ckg:overNumber ?over; ckg:hasDismissal ?wicket. FILTER(?over>=16) ?wicket ckg:dismissalKind ?kind. FILTER(?kind NOT IN ("run out","retired hurt","retired out","obstructing the field")) ?bowler rdfs:label ?bowlerName.} GROUP BY ?bowlerName ORDER BY DESC(?wickets) LIMIT 20'''),
('08_runs_by_phase',P+'''SELECT ?phase (SUM(?runs) AS ?runs) (COUNT(?delivery) AS ?deliveries) WHERE {?delivery ckg:inPhase ?phase; ckg:totalRuns ?runs.} GROUP BY ?phase ORDER BY ?phase'''),
('09_batter_bowler_matchups',P+'''SELECT ?batterName ?bowlerName (COUNT(?delivery) AS ?balls) (SUM(?runs) AS ?runs) WHERE {?delivery ckg:hasStriker ?batter; ckg:hasBowler ?bowler; ckg:runsOffBat ?runs. ?batter rdfs:label ?batterName. ?bowler rdfs:label ?bowlerName.} GROUP BY ?batterName ?bowlerName HAVING(COUNT(?delivery)>=12) ORDER BY DESC(?runs) LIMIT 30'''),
('10_first_innings_score_by_venue',P+'''SELECT ?venueName (AVG(?score) AS ?averageScore) (COUNT(?match) AS ?matches) WHERE { {SELECT ?match ?venueName (SUM(?runs) AS ?score) WHERE {?match ckg:playedAtVenue ?venue; ckg:hasInnings ?innings. ?venue rdfs:label ?venueName. ?innings ckg:inningsNumber 1; ckg:hasOver/ckg:hasDelivery/ckg:totalRuns ?runs.} GROUP BY ?match ?venueName} } GROUP BY ?venueName ORDER BY DESC(?averageScore)'''),
('11_inferred_bowling_nemeses',P+'''SELECT ?bowlerName ?batterName ?wickets ?matches WHERE {?bowler ckg:hasDominantMatchupAgainst ?batter; rdfs:label ?bowlerName. ?batter rdfs:label ?batterName. ?fact a ckg:InferredFact; ckg:inferredBowler ?bowler; ckg:inferredBatter ?batter; ckg:ruleName "bowling-nemesis-v1"; ckg:creditedWicketCount ?wickets; ckg:qualifyingMatchCount ?matches.} ORDER BY DESC(?wickets) LIMIT 100'''),
('12_inferred_death_over_specialists',P+'''SELECT ?playerName ?wickets ?matches WHERE {?player a ckg:DeathOverSpecialist; rdfs:label ?playerName. ?fact a ckg:InferredFact; ckg:inferredPlayer ?player; ckg:creditedWicketCount ?wickets; ckg:qualifyingMatchCount ?matches.} ORDER BY DESC(?wickets)'''),
('13_venue_dismissal_detail',P+'''SELECT ?batterName ?bowlerName ?venueName ?kind ?matchId WHERE {?match ckg:hasInnings/ckg:hasOver/ckg:hasDelivery ?delivery; ckg:playedAtVenue ?venue; ckg:sourceMatchId ?matchId. ?delivery ckg:hasStriker ?batter; ckg:hasBowler ?bowler; ckg:hasDismissal ?wicket. ?wicket ckg:dismissalKind ?kind. ?venue rdfs:label ?venueName. ?batter rdfs:label ?batterName. ?bowler rdfs:label ?bowlerName.} LIMIT 500'''),
('14_team_matches_and_results',P+'''SELECT ?teamName (COUNT(DISTINCT ?match) AS ?matches) (COUNT(DISTINCT ?won) AS ?wins) WHERE {?team rdfs:label ?teamName. ?match ckg:participatedIn ?team. OPTIONAL {?won ckg:winner ?team.}} GROUP BY ?teamName ORDER BY DESC(?wins)''')]

def main():
    log=[]
    for name,query in queries:
        (Q/(name+'.rq')).write_text(query+'\n',encoding='utf-8')
        result=G.query(query); vars=[str(v) for v in result.vars]
        rows=[[str(x) if x is not None else '' for x in row] for row in result]
        with (R/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f); w.writerow(vars); w.writerows(rows)
        log.append(f'{name}: EXECUTED, {len(rows)} rows')
    (R/'execution_log.txt').write_text('\n'.join(log)+f'\nGraph triples queried: {len(G)}\n',encoding='utf-8')
    print('\n'.join(log)); print(f'Graph triples queried: {len(G)}')
if __name__=='__main__': main()
