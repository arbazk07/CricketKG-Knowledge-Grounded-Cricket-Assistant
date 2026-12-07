# CricketKG live demo and viva guide

## The one sentence to remember

**CricketKG turns Pakistan Super League ball-by-ball records into an RDF knowledge graph, asks graph questions with SPARQL, derives two transparent rule-based relations, traces multi-hop evidence, and presents evidence-linked answers in a Streamlit app.**

## Before class: open these in this order

1. Open the project folder `CricketKG_Iteration1_CricketKG` in File Explorer and keep a PowerShell window at that folder. Do not show `.env` or type the API key on screen.
2. Start the app: `python -m streamlit run application/app.py`. Leave its browser tab on **Overview**. In **Ask the assistant**, choose **“Which PSL venues have the most matches in this dataset?”** for the main answer demo; it routes to the saved venue-count SPARQL output. Expand one or two supporting records and explain that the LLM summarizes retrieved rows. Then try **“What will Babar Azam score in the next PSL final?”** to show no-evidence abstention. The no-evidence case returns before calling the LLM.
3. Open GraphDB Desktop and create a local repository, e.g. `cricketkg-demo`. Import `Ontology/cricketkg_ontology.ttl`, `RDF_Knowledge_Graph/cricketkg_instances.ttl`, and `Inference/inferred_facts.ttl` into that repository. The full instance Turtle is about 68 MB; wait for import to finish before class. Keep the SPARQL editor open. A query file can be opened from `Queries/` and pasted into the editor. The local GraphDB application is installed on this laptop.
4. Open `Ontology/cricketkg_ontology.ttl` in Protégé. Protégé was not found in the standard installation locations during this audit. Download the current Windows ZIP from [Protégé Desktop](https://protege.stanford.edu/software/) and follow [the Windows extraction/launch steps](https://protegeproject.github.io/protege/installation/windows/); it includes its own Java runtime. Open the ontology directly; it is Turtle syntax. Keep the Classes and Object properties tabs ready.
5. Open `Ontology/cricketkg_tbox.drawio` in diagrams.net (Draw.io) or export it to PDF. Also keep `Report/demo_viva_guide.md`, `Queries/COMPETENCY_QUESTIONS.md`, and `Inference/inference_proofs.md` ready.
6. Confirm the current commit with `git rev-parse --short HEAD`; show the repository page and README when asked. Keep the internet login and API key off screen.

**This PC’s readiness at the time of this audit:** the Streamlit app starts and returns `ok` from `http://localhost:8501/_stcore/health`. Protégé was not found in the standard install locations. GraphDB Desktop is installed, but it did not expose a targetable window or local SPARQL endpoint during this check. Before presenting, open GraphDB manually, create/load the repository, and run Q01, Q10, Q12 and Q15 there. Do not say those are live-verified until they return results on the demo laptop.

**Suggested pair positions:** one teammate drives GraphDB; another drives the app and Protégé; a third keeps the diagram, query list, and README ready and explains the conversion/inference code. These are demo roles, not claims about who authored which contribution. Each person should describe only work they can substantiate from their own contribution.

## Twenty-minute run of show

| Time | Screen | What to say/do |
|---|---|---|
| 0:00–1:30 | Problem + dashboard | Explain the question: how can ball-by-ball PSL data support inspectable tactical and matchup questions? State scope: 357 matches, 83,799 deliveries, one bundled Cricsheet PSL archive. Show the dashboard. |
| 1:30–4:30 | Draw.io TBox, then Protégé | Identify classes, subclass links, object-property arrows, domains and ranges. Show the same names in Protégé. Explain the TBox/ABox distinction. |
| 4:30–7:00 | Dataset + conversion | Show one source JSON file inside `Dataset/source/psl_json.zip`; then `Dataset/convert_cricsheet_to_rdf.py`, one chunk in `results/match_graphs/`, and the corresponding graph node/edge in GraphDB. Explain URI naming and provenance. |
| 7:00–11:30 | GraphDB SPARQL | Run one aggregate query (Q01 or Q03), one multi-hop aggregate (Q10), the event-correct dismissal query (Q15), and one inference query (Q12 after importing inferred facts). Explain each clause and point to the result. Keep the 14 original query files available in `Queries/`. |
| 11:30–14:00 | Inference | Show the rule in `Inference/inference_proofs.md`, then a materialized triple and its `InferredFact` proof record in GraphDB. Explain at least three examples/records and how they differ from source facts. |
| 14:00–17:30 | App live | Answer an instructor-selected supported question. Point from answer to evidence IDs/routes and graph records. Then ask “What will Babar Azam score in the next PSL final?” and show the no-evidence abstention. |
| 17:30–19:00 | Results + limitation | Show paired comparison and multi-hop validation summaries. Explain factual match, citation validity, and coverage separately; name a real limitation. |
| 19:00–20:00 | GitHub + wrap | Show repository, README setup steps, query directory, and `git rev-parse --short HEAD`. Invite a question about a team member’s verifiable work. |

If the instructor asks an unscheduled query, explain its intended pattern, edit it visibly, and run it in GraphDB. Do not spend time searching for a property name: use the TBox diagram.

## Problem, scope, and competency questions

The source is Cricsheet’s Pakistan Super League match archive, distributed with its README, attribution, and ODC-By license in `Dataset/source/psl_json.zip`. Python reads each JSON match; RDFLib creates explicit RDF triples. The converter processes one match at a time, writes one Turtle graph per match, and uses SQLite for deduplication when building the combined graph. This produces 357 match files, 83,799 delivery events, and 1,086,248 explicit instance statements.

The fourteen repository questions are in `Queries/COMPETENCY_QUESTIONS.md`; each has an `.rq` and saved CSV in `Queries/results/`:

| Query | What it asks |
|---|---|
| Q01 | Match counts by venue |
| Q02 | Match counts by season |
| Q03 | Match winners |
| Q04 | Batter runs |
| Q05 | Fours and sixes |
| Q06 | Credited bowler wickets |
| Q07 | Credited death-over wickets |
| Q08 | Runs by match phase |
| Q09 | Batter–bowler totals for pairs with at least 12 balls |
| Q10 | Average first-innings score by venue |
| Q11 | Inferred repeated-dismissal matchups |
| Q12 | Inferred death-over specialists |
| Q13 | Original saved dismissal-detail query/result used in the fixed baseline |
| Q14 | Team appearances and wins |
| Q15 | Dismissed player, credited bowler, venue, and source match on the same event (recommended live dismissal demo) |

Competency questions describe what the knowledge base must answer; they are requirements, not query-language features. The saved CSVs are the local query-runner outputs for the original 14. Q15 is an event-corrected live query: it binds the dismissed player from the Dismissal node, not the delivery striker, and filters dismissals that are not credited to the bowler. The GraphDB screenshots are selected checks only: do not claim all original queries were independently executed in GraphDB unless you run them there live.

## TBox, ABox, vocabulary, and constraints

**TBox** means schema: classes and property declarations. **ABox** means instance facts: actual players, matches, deliveries, scores, and dismissals. Both are RDF triples in Turtle. A triple has a **subject, predicate, object**: for example, `delivery_... ckg:hasBowler player_...`. Here the delivery is the subject, `hasBowler` the predicate/edge, and the bowler the object/node.

The ontology now has **157 statements, 19 classes, 23 object properties, and 20 datatype properties**. It uses OWL class/property declarations plus RDFS `subClassOf`, `domain`, and `range`; `sameTeamAs` is additionally declared an OWL symmetric property. These are schema axioms and intended typing constraints. They are not database NOT NULL/foreign-key/cardinality checks, and the project does not define SHACL shapes or cardinality restrictions. Under RDFS/OWL semantics, domain and range can entail types; they do not reject an invalid row by themselves.

### Classes (19)

`Player`, `Batter`, `Bowler`, `Team`, `Match`, `Season`, `Venue`, `Innings`, `Over`, `Delivery`, `Dismissal`, `MatchPhase`, `PowerplayPhase`, `MiddleOversPhase`, `DeathOverPhase`, `DeathOverSpecialist`, `PowerplaySpecialist`, `SourceDataset`, `InferredFact`.

Subclass links: `Batter → Player`; `Bowler → Player`; `PowerplayPhase`, `MiddleOversPhase`, `DeathOverPhase → MatchPhase`; `DeathOverSpecialist → Bowler`; `PowerplaySpecialist → Batter`.

### Object properties (edges)

| Property | Domain → range | Meaning |
|---|---|---|
| `playedAtVenue` | Match → Venue | venue where match took place |
| `participatedIn` | Match → Team | participating team |
| `winner` | Match → Team | winning team |
| `playerOfMatch` | Match → Player | award recipient |
| `memberOf` | Player → Team | team association in source data |
| `hasInnings` | Match → Innings | match contains innings |
| `battingTeam` | Innings → Team | batting side in innings |
| `hasOver` | Innings → Over | innings contains over |
| `hasDelivery` | Over → Delivery | over contains ball event |
| `hasStriker`, `hasNonStriker` | Delivery → Batter | batters at crease for event |
| `hasBowler` | Delivery → Bowler | delivering bowler |
| `inPhase` | Delivery → MatchPhase | delivery’s phase classification |
| `hasDismissal` | Delivery → Dismissal | dismissal event on delivery |
| `dismissedPlayer` | Dismissal → Player | player dismissed |
| `dismissedBy` | Dismissal → Bowler | bowler recorded by converter |
| `assistedBy` | Dismissal → Player | assisting fielder, where supplied |
| `derivedFrom` | InferredFact → Delivery | sample supporting source event |
| `inferredPlayer`, `inferredBowler` | InferredFact → Bowler | inferred bowler entity |
| `inferredBatter` | InferredFact → Batter | inferred matchup batter |
| `hasDominantMatchupAgainst` | Bowler → Batter | inferred repeated-dismissal relation |
| `sameTeamAs` | Player → Player | symmetric player/team association relation |

Datatype properties carry literal values: `matchDate` (Match/date), `sourceMatchId` (Match/string), `matchType` (Match/string), `season` (Match/string), `tournament` (Match/string), `inningsNumber` (integer), `overNumber` (integer), `ballNumber` (Delivery/integer), `runsOffBat` (Delivery/integer), `extraRuns` (Delivery/integer), `extra_byes`, `extra_legbyes`, `extra_noballs`, `extra_penalty`, `extra_wides` (Delivery/integer), `totalRuns` (Delivery/integer), `dismissalKind` (Dismissal/string), `creditedWicketCount` and `qualifyingMatchCount` (InferredFact/integer), `ruleName` (InferredFact/string). `inningsNumber` and `overNumber` have ranges but no declared domain in this ontology.

The path used to explain a dismissal at a venue is: **Match —playedAtVenue→ Venue** and **Match —hasInnings→ Innings —hasOver→ Over —hasDelivery→ Delivery —hasDismissal→ Dismissal —dismissedPlayer→ Player**; the event also links to `dismissedBy` and `dismissalKind`. A multi-hop answer is a path assembled from multiple explicit edges; it does not mean the entire path is one stored triple.

## Rules and inferred facts

The materializer is `Inference/materialize_inferences.py`; it scans match chunks and writes `Inference/inferred_facts.ttl` plus proof CSV/Markdown. These are deterministic project rules, not machine learning, embeddings, or official cricket labels:

1. **Death-over specialist:** at least 30 bowler-credited dismissals in overs 16–20, across at least 10 distinct matches. Run out, retired hurt, retired out, and obstructing the field are excluded. The bowler is typed `ckg:DeathOverSpecialist`; a reified `ckg:InferredFact` stores the rule name, wicket count, distinct-match count, and sample `derivedFrom` delivery links.
2. **Repeated-dismissal matchup:** infer `bowler ckg:hasDominantMatchupAgainst batter` after at least 3 credited dismissals of that batter in at least 3 distinct matches. An `InferredFact` records the two players, rule name, counts, and source deliveries.

Examples documented in the proof file: Shaheen Shah Afridi (68 qualifying wickets / 42 matches), Hasan Ali (58 / 40), Wahab Riaz (56 / 43); Haris Rauf → Khushdil Shah (7 / 7), Shadab Khan → Mohammad Rizwan (7 / 7), and Shadab Khan → Fakhar Zaman (5 / 5). Show at least three proof records. **Explicit fact**: a source delivery states its bowler and dismissal. **Inferred fact**: a rule derives the specialist type or repeated matchup after aggregating many explicit events. The inferred graph has 1,155 statements.

## SPARQL mini-primer for the viva

SPARQL `WHERE` matches graph patterns. A dot means both patterns must match; a semicolon reuses the same subject. `FILTER` excludes bindings that fail a condition; `GROUP BY` creates groups for aggregation; `COUNT`/`SUM`/`AVG` calculate values; `ORDER BY DESC(...)` sorts high-to-low; `LIMIT` caps rows. `OPTIONAL` is a left-join: Q14 keeps a participating team even if no winner triple matches and then reports no win binding (counted as zero in this query’s aggregate behavior). No current query contains `UNION`. If asked what removing `UNION` does: UNION combines the result bindings from alternative graph patterns; removing it removes those alternatives, so only the remaining branch can match. State that this is a language concept and point out it is not used in this project’s saved queries. Do not change the query arbitrarily during the demo.

Simple live query (counts matches by venue):

```sparql
PREFIX ckg: <http://example.org/cricketkg#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?venueName (COUNT(DISTINCT ?match) AS ?matches)
WHERE {
  ?match ckg:playedAtVenue ?venue .
  ?venue rdfs:label ?venueName .
}
GROUP BY ?venueName
ORDER BY DESC(?matches)
```

Multi-hop live query (first-innings average by venue; joins Match→Innings→Over→Delivery and sums delivery totals): open `Queries/10_first_innings_score_by_venue.rq` in GraphDB. Trace every `?match`, `?innings`, `?over`, `?delivery` variable to the diagram. For an event-specific dismissal with venue, use `Queries/15_credited_dismissals_with_provenance.rq`; it follows the Dismissal’s `dismissedPlayer`, which is the correct event participant even when the dismissed player was the non-striker. Query execution should be live on the imported repository.

If asked “what changes if I delete this edge/triple?”, explain that only query paths requiring that assertion can stop matching; any already materialized inferred graph remains present until the inference file is regenerated. If asked about an edge’s meaning/domain, find it in the table/diagram and explain domain as the subject type, range as the object type.

## App and evaluation

The app is started by `python -m streamlit run application/app.py`. Its retrieval layer selects known SPARQL result rows or bounded explicit graph paths, creates evidence IDs/context, and only then calls the configured LLM (`gpt-4o-mini`). It displays route/evidence with the answer. If no graph evidence is retrieved, it abstains before model invocation. For the main demo, use **“Which PSL venues have the most matches in this dataset?”** because it asks for a query-backed aggregate. The Karachi Kings venue question uses a capped path set, so answers can be partial; if you use it, explicitly call the output a sample of evidence and show the “Capped” status. The citation checker accepts comma-separated valid IDs grouped inside brackets. For a clear no-evidence check ask about a future score not present in historical data.

In a live run on this laptop, the venue question used route `01_matches_by_venue`, returned all eight saved venue rows with context status **Complete**, and the answer citations passed validation. The separate future-score prompt returned zero evidence, displayed the abstention message, and did not generate an answer. At the question box, use the dropdown examples to avoid typing differences.

Saved comparison: ten fixed questions, same `gpt-4o-mini` configuration for question-only and grounded prompts. The review records 0/10 baseline factual matches, 10/10 grounded factual matches, 9/10 citation-ID valid, and 72/619 answer-key rows covered (11.6%). These are separate measures: a correct stated subset can still be incomplete; one grounded answer had citation IDs not in supplied context. The project’s real limitation is narrow deterministic natural-language routing, bounded/capped retrieval, and incomplete answer-row coverage. Don’t call it an embeddings system; it has no embedding model/vector search. Don’t rerun the paid comparison during the viva.

## Likely viva questions and short answers

**Which option/approach did you choose?** “Option C: multi-hop knowledge graph reasoning. The reasoner searches bounded paths over explicit RDF edges and returns intermediate nodes and provenance. We also have separate symbolic rules and a grounded LLM interface; we do not use embeddings.”

**What is the problem statement?** “Make ball-by-ball PSL facts queryable and traceable, and answer tactical questions with explicit graph evidence rather than unsupported model recall.”

**What is a competency question?** “A natural-language requirement a knowledge base should answer. We listed 14 and mapped each to a SPARQL query or inference output.”

**Is this multi-hop?** “Yes. For example a match-to-dismissed-player answer traverses Match→Innings→Over→Delivery→Dismissal→Player. Each edge is explicit; the combined relation is computed by traversal.”

**What are the edges?** “RDF predicates such as `hasInnings`, `hasDelivery`, and `hasDismissal`; each has a declared domain and range in the TBox.”

**How did non-RDF source become RDF?** “The source is JSON, not RDF. The Python converter reads each match, creates URI nodes for match/innings/over/delivery/dismissal, adds typed literals and relation triples using RDFLib, and serializes Turtle.”

**What does TBox/ABox mean?** “TBox is the ontology vocabulary/schema; ABox is the actual match, player, delivery and dismissal assertions.”

**Which RDF library?** “RDFLib in Python; the query files use SPARQL 1.1.”

**Where do rules and embeddings interact?** “The two rule inferences are symbolic threshold rules over explicit graph evidence. We did not implement embeddings.”

**If two scores tie, which wins?** “A tie remains a tie; the query’s ordering does not establish a semantic preference. We report both equal values rather than inventing a tie-break rule.”

**Why did you choose that answer over ground truth?** “For a stored graph fact, the graph/source evidence is authoritative. The LLM formats the retrieved evidence; it does not outrank the graph. Our evaluation separately checks factual match, valid evidence IDs, and answer-row coverage.”

**Can this prove a missing fact is false?** “No. The graph is a finite dataset. No match from a bounded query means no evidence found in the searched scope, not a universal negative.”

**What is the limitation/error?** “Routing is pattern-based and retrieval can be capped; the measured answer-row coverage was 11.6%, and one grounded response had invalid evidence IDs. We show those separately from the 10/10 stated-fact match.”

**What did each person do?** “Use a specific contribution that you personally completed and can demonstrate in the repository. The committed history is under the repository account; do not claim Git commit authorship that the history does not show.”

## Final checks

- [ ] GraphDB repository loaded with ontology + explicit ABox + inferred triples; query editor returns results.
- [ ] Protégé opens `Ontology/cricketkg_ontology.ttl`; the draw.io conceptual TBox is open.
- [ ] Streamlit site loads and the instructor-selected question has a usable answer/evidence route.
- [ ] No-evidence question visibly abstains.
- [ ] Q01, Q10, and Q12 `.rq` files are easy to open; all 14 query files are present.
- [ ] Inference proof file and at least three examples are ready.
- [ ] GitHub repo/README and current short commit hash are ready.
- [ ] Every student can explain their actual contribution; keep `.env` hidden.
