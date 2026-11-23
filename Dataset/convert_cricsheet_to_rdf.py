"""Build the CricketKG PSL graph from the supplied Cricsheet JSON ZIP.

Usage: python Dataset/convert_cricsheet_to_rdf.py [path/to/psl_json.zip]
Requires rdflib (pip install rdflib). Source match files are read in-place.
"""
from __future__ import annotations
import json, re, sys, zipfile
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD, URIRef

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ZIP = ROOT / "Dataset" / "source" / "psl_json.zip"
INPUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_ZIP
OUT = ROOT / "RDF_Knowledge_Graph" / "cricketkg_instances.ttl"
CKG = Namespace("http://example.org/cricketkg#")
CRICSHEET = "https://cricsheet.org/"

def slug(s: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", s.strip()).strip("_").lower() or "unknown"

def add(g, s, p, o): g.add((s, p, o))

def main():
    if not INPUT.exists(): raise SystemExit(f"Source archive not found: {INPUT}")
    g = Graph(); g.bind("ckg", CKG); g.bind("rdfs", RDFS); g.bind("xsd", XSD)
    for phase, cls, label in [("powerplay", CKG.PowerplayPhase, "Powerplay"), ("middle", CKG.MiddleOversPhase, "Middle overs"), ("death", CKG.DeathOverPhase, "Death overs")]:
        entity=CKG["phase_"+phase]; add(g,entity,RDF.type,cls); add(g,entity,RDFS.label,Literal(label))
    match_count = 0; delivery_count = 0
    with zipfile.ZipFile(INPUT) as z:
        names = sorted(n for n in z.namelist() if n.lower().endswith(".json") and "/" not in n)
        for filename in names:
            data = json.loads(z.read(filename))
            info = data["info"]; match_count += 1
            mid = Path(filename).stem
            m = CKG[f"match_{mid}"]
            add(g,m,RDF.type,CKG.Match); add(g,m,RDFS.label,Literal(f"PSL match {mid}"))
            add(g,m,CKG.sourceMatchId,Literal(mid)); add(g,m,CKG.matchDate,Literal(info["dates"][0],datatype=XSD.date))
            add(g,m,CKG.matchType,Literal(info.get("match_type","unknown")))
            add(g,m,CKG.season,Literal(str(info.get("season","unknown"))))
            event=info.get("event",{}); add(g,m,CKG.tournament,Literal(event.get("name","Pakistan Super League")))
            venue_name=info.get("venue","Unknown venue"); venue=CKG["venue_"+slug(venue_name)]
            add(g,venue,RDF.type,CKG.Venue); add(g,venue,RDFS.label,Literal(venue_name)); add(g,m,CKG.playedAtVenue,venue)
            teams=info.get("teams",[])
            for team_name in teams:
                t=CKG["team_"+slug(team_name)]; add(g,t,RDF.type,CKG.Team); add(g,t,RDFS.label,Literal(team_name)); add(g,m,CKG.participatedIn,t)
            player_team={p:t for t,ps in info.get("players",{}).items() for p in ps}
            for player,team_name in player_team.items():
                p=CKG["player_"+slug(player)]; t=CKG["team_"+slug(team_name)]
                add(g,p,RDF.type,CKG.Player); add(g,p,RDFS.label,Literal(player)); add(g,p,CKG.memberOf,t)
            for ix,innings in enumerate(data.get("innings",[]),1):
                inn=CKG[f"innings_{mid}_{ix}"]; add(g,inn,RDF.type,CKG.Innings); add(g,inn,CKG.inningsNumber,Literal(ix,datatype=XSD.integer)); add(g,m,CKG.hasInnings,inn)
                batting=innings.get("team","Unknown"); add(g,inn,CKG.battingTeam,CKG["team_"+slug(batting)])
                for od in innings.get("overs",[]):
                    on=int(od.get("over",0))+1; over=CKG[f"over_{mid}_{ix}_{on}"]
                    add(g,over,RDF.type,CKG.Over); add(g,over,CKG.overNumber,Literal(on,datatype=XSD.integer)); add(g,inn,CKG.hasOver,over)
                    phase="powerplay" if on<=6 else "middle" if on<=15 else "death"
                    for ball,delivery in enumerate(od.get("deliveries",[]),1):
                        delivery_count+=1; d=CKG[f"delivery_{mid}_{ix}_{on}_{ball}"]
                        add(g,d,RDF.type,CKG.Delivery); add(g,over,CKG.hasDelivery,d); add(g,d,CKG.ballNumber,Literal(ball,datatype=XSD.integer)); add(g,d,CKG.inningsNumber,Literal(ix,datatype=XSD.integer))
                        add(g,d,CKG.overNumber,Literal(on,datatype=XSD.integer)); add(g,d,CKG.inPhase,CKG["phase_"+phase])
                        batter=CKG["player_"+slug(delivery["batter"])]; bowler=CKG["player_"+slug(delivery["bowler"])]; non=CKG["player_"+slug(delivery["non_striker"])]
                        add(g,batter,RDF.type,CKG.Batter); add(g,bowler,RDF.type,CKG.Bowler); add(g,non,RDF.type,CKG.Batter)
                        add(g,d,CKG.hasStriker,batter); add(g,d,CKG.hasBowler,bowler); add(g,d,CKG.hasNonStriker,non)
                        runs=delivery["runs"]; add(g,d,CKG.runsOffBat,Literal(runs.get("batter",0),datatype=XSD.integer)); add(g,d,CKG.extraRuns,Literal(runs.get("extras",0),datatype=XSD.integer)); add(g,d,CKG.totalRuns,Literal(runs.get("total",0),datatype=XSD.integer))
                        extras=delivery.get("extras",{})
                        for kind,value in extras.items(): add(g,d,CKG["extra_"+slug(kind)],Literal(value,datatype=XSD.integer))
                        for wi,wicket in enumerate(delivery.get("wickets",[]),1):
                            w=CKG[f"dismissal_{mid}_{ix}_{on}_{ball}_{wi}"]; out=CKG["player_"+slug(wicket["player_out"])]
                            add(g,w,RDF.type,CKG.Dismissal); add(g,w,CKG.dismissalKind,Literal(wicket.get("kind","unknown"))); add(g,d,CKG.hasDismissal,w); add(g,w,CKG.dismissedPlayer,out); add(g,w,CKG.dismissedBy,bowler)
                            for fielder in wicket.get("fielders",[]):
                                fp=CKG["player_"+slug(fielder["name"])]; add(g,fp,RDF.type,CKG.Player); add(g,fp,RDFS.label,Literal(fielder["name"])); add(g,w,CKG.assistedBy,fp)
            outcome=info.get("outcome",{})
            if outcome.get("winner"): add(g,m,CKG.winner,CKG["team_"+slug(outcome["winner"])])
            for pom in info.get("player_of_match",[]): add(g,m,CKG.playerOfMatch,CKG["player_"+slug(pom)])
    g.serialize(destination=str(OUT),format="turtle",encoding="utf-8")
    print(f"Source: {INPUT.name}; matches: {match_count}; deliveries: {delivery_count}; triples: {len(g)}")
    print(f"Output: {OUT}")

if __name__ == "__main__": main()
