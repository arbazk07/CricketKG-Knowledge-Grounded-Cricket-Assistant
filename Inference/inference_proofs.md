# Inference proofs

Rule A: classify a bowler as `ckg:DeathOverSpecialist` when their bowler-credited dismissals in overs 16–20 total at least 30 across at least 10 distinct PSL matches. Run-outs, retired hurt/out, and obstructing-the-field dismissals are excluded. Rule B: infer `ckg:hasDominantMatchupAgainst` from a bowler to a batter when the bowler has at least 3 credited dismissals of that batter across at least 3 distinct PSL matches. Thresholds are project-defined heuristics, not Cricsheet claims.

Evidence is counted from the match-level RDF graphs generated from Cricsheet ball events; sample delivery URIs identify graph events and match IDs identify their source JSON files.

## Shaheen Shah Afridi
- Conclusion: DeathOverSpecialist
- Rule inputs: 68 credited wickets in overs 16–20 across 42 distinct matches.
- Sample source match IDs: 1128837, 1128837, 1128837, 1128837, 1128837, 1128841
- Sample event evidence:
  - `http://example.org/cricketkg#delivery_1128837_1_16_3` — dismissal `http://example.org/cricketkg#dismissal_1128837_1_16_3_1`
  - `http://example.org/cricketkg#delivery_1128837_1_16_4` — dismissal `http://example.org/cricketkg#dismissal_1128837_1_16_4_1`
  - `http://example.org/cricketkg#delivery_1128837_1_16_6` — dismissal `http://example.org/cricketkg#dismissal_1128837_1_16_6_1`
  - `http://example.org/cricketkg#delivery_1128837_1_20_3` — dismissal `http://example.org/cricketkg#dismissal_1128837_1_20_3_1`
  - `http://example.org/cricketkg#delivery_1128837_1_20_4` — dismissal `http://example.org/cricketkg#dismissal_1128837_1_20_4_1`
  - `http://example.org/cricketkg#delivery_1128841_1_20_3` — dismissal `http://example.org/cricketkg#dismissal_1128841_1_20_3_1`

## Hasan Ali
- Conclusion: DeathOverSpecialist
- Rule inputs: 58 credited wickets in overs 16–20 across 40 distinct matches.
- Sample source match IDs: 1076004, 1076004, 1076009, 1128831, 1168828, 1168828
- Sample event evidence:
  - `http://example.org/cricketkg#delivery_1076004_1_19_1` — dismissal `http://example.org/cricketkg#dismissal_1076004_1_19_1_1`
  - `http://example.org/cricketkg#delivery_1076004_1_19_3` — dismissal `http://example.org/cricketkg#dismissal_1076004_1_19_3_1`
  - `http://example.org/cricketkg#delivery_1076009_2_17_3` — dismissal `http://example.org/cricketkg#dismissal_1076009_2_17_3_1`
  - `http://example.org/cricketkg#delivery_1128831_1_18_2` — dismissal `http://example.org/cricketkg#dismissal_1128831_1_18_2_1`
  - `http://example.org/cricketkg#delivery_1168828_2_19_2` — dismissal `http://example.org/cricketkg#dismissal_1168828_2_19_2_1`
  - `http://example.org/cricketkg#delivery_1168828_2_19_4` — dismissal `http://example.org/cricketkg#dismissal_1168828_2_19_4_1`

## Wahab Riaz
- Conclusion: DeathOverSpecialist
- Rule inputs: 56 credited wickets in overs 16–20 across 43 distinct matches.
- Sample source match IDs: 1075988, 1075988, 1076004, 1076004, 1076006, 1076006
- Sample event evidence:
  - `http://example.org/cricketkg#delivery_1075988_1_18_1` — dismissal `http://example.org/cricketkg#dismissal_1075988_1_18_1_1`
  - `http://example.org/cricketkg#delivery_1075988_1_18_3` — dismissal `http://example.org/cricketkg#dismissal_1075988_1_18_3_1`
  - `http://example.org/cricketkg#delivery_1076004_1_18_3` — dismissal `http://example.org/cricketkg#dismissal_1076004_1_18_3_1`
  - `http://example.org/cricketkg#delivery_1076004_1_20_4` — dismissal `http://example.org/cricketkg#dismissal_1076004_1_20_4_1`
  - `http://example.org/cricketkg#delivery_1076006_1_17_5` — dismissal `http://example.org/cricketkg#dismissal_1076006_1_17_5_1`
  - `http://example.org/cricketkg#delivery_1076006_1_20_6` — dismissal `http://example.org/cricketkg#dismissal_1076006_1_20_6_1`

## Bowling nemesis rule examples

### Haris Rauf → Khushdil Shah
- Inferred relation: `ckg:hasDominantMatchupAgainst`
- Rule inputs: 7 credited dismissals across 7 distinct matches.
- Sample source match IDs: 1293016, 1293033, 1354943, 1354954, 1475243, 1475261

### Shadab Khan → Mohammad Rizwan
- Inferred relation: `ckg:hasDominantMatchupAgainst`
- Rule inputs: 7 credited dismissals across 7 distinct matches.
- Sample source match IDs: 1354930, 1354947, 1416476, 1416505, 1475244, 1475250

### Shadab Khan → Fakhar Zaman
- Inferred relation: `ckg:hasDominantMatchupAgainst`
- Rule inputs: 5 credited dismissals across 5 distinct matches.
- Sample source match IDs: 1075999, 1168820, 1211648, 1293011, 1416472
