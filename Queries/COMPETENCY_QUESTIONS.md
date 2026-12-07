# Competency questions and query mapping

| ID | Competency question | Category | KG path / query |
|---|---|---|---|
| CQ1 | Which PSL venues have the most matches in this dataset? | Aggregation | Match → playedAtVenue → Venue; Q01 |
| CQ2 | How many PSL matches are available for each season? | Aggregation | Match.season; Q02 |
| CQ3 | Which teams won the most matches? | Aggregation | Match → winner → Team; Q03 |
| CQ4 | Which batters scored the most runs across the dataset? | Aggregation | Delivery → hasStriker → Player; Q04 |
| CQ5 | Which batters scored the most runs from fours and sixes? | Filtering + aggregation | Delivery.runsOffBat filtered to 4 or 6; Q05 |
| CQ6 | Which bowlers qualify as death-over specialists under the project's explicit rule? | Inference | DeathOverSpecialist rule output, Q07 inputs → inferred type, Q12 |
| CQ7 | How do runs and delivery counts compare across powerplay, middle, and death phases? | Aggregation | Delivery → inPhase; Q08 |
| CQ8 | Which batter-bowler matchups have the highest run totals among pairs with at least 12 balls? | Filtering + aggregation, LLM-challenging exact computation | Delivery → hasStriker / hasBowler; Q09 |
| CQ9 | Which dismissed batters, bowlers, venues, and source matches are linked by the same dismissal event? | Multi-hop traversal | Match → Innings → Over → Delivery → Dismissal; Q13 |
| CQ10 | What is the average first-innings score at each venue? | Multi-hop + aggregation | Match → Innings → Over → Delivery; Q10 |
| CQ11 | Which bowler-batter pairs meet the defined repeated-dismissal threshold for an inferred dominant matchup? | Inference | Explicit dismissals → `ckg:hasDominantMatchupAgainst`; Q11 |
| CQ12 | Which teams have the most match appearances and wins? | Aggregation | Match → participatedIn / winner → Team; Q14 |
| CQ13 | Which match venues and seasons account for the largest share of the dataset? | Multi-hop / aggregation | Match → Venue plus season; Q01 + Q02 |
| CQ14 | For a dismissal, which venue hosted the match and which bowler dismissed the batter? | Multi-hop, LLM-challenging exact lookup | Match → Innings → Over → Delivery → Dismissal plus Venue; Q13 |

The fourteen original `.rq` files have saved CSV exports in `results/` and are validated against the preserved Iteration 1 regression baseline. Q12 is inference-dependent and requires loading `Inference/inferred_facts.ttl` along with the instance graph. For a corrected live dismissal-detail demonstration, also use `15_credited_dismissals_with_provenance.rq`: it retrieves the dismissed player from the event itself and excludes dismissal kinds that are not credited to a bowler.
