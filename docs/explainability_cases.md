# Explainability case studies

These cases are generated from the executed and oracle-checked multi-hop outputs. They report graph answers and paths. Paired LLM responses are preserved separately in `reasoning/evaluation/grounded_llm_comparison.json` and linked to the original competency questions in the evaluation review.

## MH-01 — Which venues hosted Karachi Kings matches?

- Starting entity: **Karachi Kings**
- Hops: **2**
- Verified unique answers (8): Dubai International Cricket Stadium, Gaddafi Stadium, Lahore, Multan Cricket Stadium, National Bank Cricket Arena, Karachi, National Stadium, Karachi, Rawalpindi Cricket Stadium, Sharjah Cricket Stadium, Sheikh Zayed Stadium, Abu Dhabi
- Oracle endpoint precision/recall: 1.000/1.000
- Knowledge type: The connecting relation is derived by traversing explicit graph facts; no new fact is asserted.
- Evidence: Every path edge is an explicit RDF triple. Source match IDs and delivery URIs are included when present.
- LLM evaluation: paired responses are reported in the CQ evaluation artifacts; this case presents graph path evidence.

### Supporting path to Dubai International Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1075988` (`explicit`)
  2. `http://example.org/cricketkg#match_1075988` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` (`explicit`)
- Source match IDs: 1075988

### Supporting path to Gaddafi Stadium, Lahore

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1128850` (`explicit`)
  2. `http://example.org/cricketkg#match_1128850` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_gaddafi_stadium_lahore` (`explicit`)
- Source match IDs: 1128850

### Supporting path to Multan Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1211651` (`explicit`)
  2. `http://example.org/cricketkg#match_1211651` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_multan_cricket_stadium` (`explicit`)
- Source match IDs: 1211651

### Supporting path to National Bank Cricket Arena, Karachi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1354925` (`explicit`)
  2. `http://example.org/cricketkg#match_1354925` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_national_bank_cricket_arena_karachi` (`explicit`)
- Source match IDs: 1354925

### Supporting path to National Stadium, Karachi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1168846` (`explicit`)
  2. `http://example.org/cricketkg#match_1168846` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_national_stadium_karachi` (`explicit`)
- Source match IDs: 1168846

### Supporting path to Rawalpindi Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1211655` (`explicit`)
  2. `http://example.org/cricketkg#match_1211655` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_rawalpindi_cricket_stadium` (`explicit`)
- Source match IDs: 1211655

### Supporting path to Sharjah Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1075993` (`explicit`)
  2. `http://example.org/cricketkg#match_1075993` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_sharjah_cricket_stadium` (`explicit`)
- Source match IDs: 1075993

### Supporting path to Sheikh Zayed Stadium, Abu Dhabi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#team_karachi_kings` — `http://example.org/cricketkg#participatedIn` → `http://example.org/cricketkg#match_1168843` (`explicit`)
  2. `http://example.org/cricketkg#match_1168843` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_sheikh_zayed_stadium_abu_dhabi` (`explicit`)
- Source match IDs: 1168843

## MH-03 — Which teams won matches played at Dubai International Cricket Stadium?

- Starting entity: **Dubai International Cricket Stadium**
- Hops: **2**
- Verified unique answers (6): Islamabad United, Karachi Kings, Lahore Qalandars, Multan Sultans, Peshawar Zalmi, Quetta Gladiators
- Oracle endpoint precision/recall: 1.000/1.000
- Knowledge type: The connecting relation is derived by traversing explicit graph facts; no new fact is asserted.
- Evidence: Every path edge is an explicit RDF triple. Source match IDs and delivery URIs are included when present.
- LLM evaluation: paired responses are reported in the CQ evaluation artifacts; this case presents graph path evidence.

### Supporting path to Islamabad United

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#match_1075986` (`explicit`)
  2. `http://example.org/cricketkg#match_1075986` — `http://example.org/cricketkg#winner` → `http://example.org/cricketkg#team_islamabad_united` (`explicit`)
- Source match IDs: 1075986

### Supporting path to Karachi Kings

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#match_1076003` (`explicit`)
  2. `http://example.org/cricketkg#match_1076003` — `http://example.org/cricketkg#winner` → `http://example.org/cricketkg#team_karachi_kings` (`explicit`)
- Source match IDs: 1076003

### Supporting path to Lahore Qalandars

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#match_1075989` (`explicit`)
  2. `http://example.org/cricketkg#match_1075989` — `http://example.org/cricketkg#winner` → `http://example.org/cricketkg#team_lahore_qalandars` (`explicit`)
- Source match IDs: 1075989

### Supporting path to Multan Sultans

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#match_1128818` (`explicit`)
  2. `http://example.org/cricketkg#match_1128818` — `http://example.org/cricketkg#winner` → `http://example.org/cricketkg#team_multan_sultans` (`explicit`)
- Source match IDs: 1128818

### Supporting path to Peshawar Zalmi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#match_1075988` (`explicit`)
  2. `http://example.org/cricketkg#match_1075988` — `http://example.org/cricketkg#winner` → `http://example.org/cricketkg#team_peshawar_zalmi` (`explicit`)
- Source match IDs: 1075988

### Supporting path to Quetta Gladiators

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#match_1075987` (`explicit`)
  2. `http://example.org/cricketkg#match_1075987` — `http://example.org/cricketkg#winner` → `http://example.org/cricketkg#team_quetta_gladiators` (`explicit`)
- Source match IDs: 1075987

## MH-05 — At which venues did bowlers dismiss Babar Azam in PSL matches?

- Starting entity: **Babar Azam**
- Hops: **7**
- Verified unique answers (8): Dubai International Cricket Stadium, Gaddafi Stadium, Lahore, Multan Cricket Stadium, National Bank Cricket Arena, Karachi, National Stadium, Karachi, Rawalpindi Cricket Stadium, Sharjah Cricket Stadium, Sheikh Zayed Stadium, Abu Dhabi
- Oracle endpoint precision/recall: 1.000/1.000
- Knowledge type: The connecting relation is derived by traversing explicit graph facts; no new fact is asserted.
- Evidence: Every path edge is an explicit RDF triple. Source match IDs and delivery URIs are included when present.
- LLM evaluation: paired responses are reported in the CQ evaluation artifacts; this case presents graph path evidence.

### Supporting path to Dubai International Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1075988_1_2_3_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1075988_1_2_3_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_hasan_ali` (`explicit`)
  3. `http://example.org/cricketkg#player_hasan_ali` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1075988_1_17_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1075988_1_17_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1075988_1_17` (`explicit`)
  5. `http://example.org/cricketkg#over_1075988_1_17` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1075988_1` (`explicit`)
  6. `http://example.org/cricketkg#innings_1075988_1` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1075988` (`explicit`)
  7. `http://example.org/cricketkg#match_1075988` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` (`explicit`)
- Source match IDs: 1075988
- Delivery URIs: http://example.org/cricketkg#delivery_1075988_1_17_1, http://example.org/cricketkg#delivery_1075988_1_2_3

### Supporting path to Gaddafi Stadium, Lahore

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1128850_2_15_3_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1128850_2_15_3_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_hasan_ali` (`explicit`)
  3. `http://example.org/cricketkg#player_hasan_ali` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1128850_2_13_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1128850_2_13_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1128850_2_13` (`explicit`)
  5. `http://example.org/cricketkg#over_1128850_2_13` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1128850_2` (`explicit`)
  6. `http://example.org/cricketkg#innings_1128850_2` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1128850` (`explicit`)
  7. `http://example.org/cricketkg#match_1128850` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_gaddafi_stadium_lahore` (`explicit`)
- Source match IDs: 1128850
- Delivery URIs: http://example.org/cricketkg#delivery_1128850_2_13_1, http://example.org/cricketkg#delivery_1128850_2_15_3

### Supporting path to Multan Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1211651_2_5_5_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1211651_2_5_5_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_mohammad_irfan` (`explicit`)
  3. `http://example.org/cricketkg#player_mohammad_irfan` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1211651_2_13_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1211651_2_13_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1211651_2_13` (`explicit`)
  5. `http://example.org/cricketkg#over_1211651_2_13` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1211651_2` (`explicit`)
  6. `http://example.org/cricketkg#innings_1211651_2` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1211651` (`explicit`)
  7. `http://example.org/cricketkg#match_1211651` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_multan_cricket_stadium` (`explicit`)
- Source match IDs: 1211651
- Delivery URIs: http://example.org/cricketkg#delivery_1211651_2_13_1, http://example.org/cricketkg#delivery_1211651_2_5_5

### Supporting path to National Bank Cricket Arena, Karachi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1354925_1_16_1_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1354925_1_16_1_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_imran_tahir` (`explicit`)
  3. `http://example.org/cricketkg#player_imran_tahir` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1354925_1_11_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1354925_1_11_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1354925_1_11` (`explicit`)
  5. `http://example.org/cricketkg#over_1354925_1_11` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1354925_1` (`explicit`)
  6. `http://example.org/cricketkg#innings_1354925_1` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1354925` (`explicit`)
  7. `http://example.org/cricketkg#match_1354925` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_national_bank_cricket_arena_karachi` (`explicit`)
- Source match IDs: 1354925
- Delivery URIs: http://example.org/cricketkg#delivery_1354925_1_11_1, http://example.org/cricketkg#delivery_1354925_1_16_1

### Supporting path to National Stadium, Karachi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1168846_2_2_6_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1168846_2_2_6_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_sameen_gul` (`explicit`)
  3. `http://example.org/cricketkg#player_sameen_gul` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1168846_2_10_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1168846_2_10_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1168846_2_10` (`explicit`)
  5. `http://example.org/cricketkg#over_1168846_2_10` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1168846_2` (`explicit`)
  6. `http://example.org/cricketkg#innings_1168846_2` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1168846` (`explicit`)
  7. `http://example.org/cricketkg#match_1168846` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_national_stadium_karachi` (`explicit`)
- Source match IDs: 1168846
- Delivery URIs: http://example.org/cricketkg#delivery_1168846_2_10_1, http://example.org/cricketkg#delivery_1168846_2_2_6

### Supporting path to Rawalpindi Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1211655_2_1_4_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1211655_2_1_4_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_dw_steyn` (`explicit`)
  3. `http://example.org/cricketkg#player_dw_steyn` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1211655_2_13_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1211655_2_13_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1211655_2_13` (`explicit`)
  5. `http://example.org/cricketkg#over_1211655_2_13` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1211655_2` (`explicit`)
  6. `http://example.org/cricketkg#innings_1211655_2` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1211655` (`explicit`)
  7. `http://example.org/cricketkg#match_1211655` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_rawalpindi_cricket_stadium` (`explicit`)
- Source match IDs: 1211655
- Delivery URIs: http://example.org/cricketkg#delivery_1211655_2_13_1, http://example.org/cricketkg#delivery_1211655_2_1_4

### Supporting path to Sharjah Cricket Stadium

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1075993_2_4_6_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1075993_2_4_6_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_mohammad_irfan_4` (`explicit`)
  3. `http://example.org/cricketkg#player_mohammad_irfan_4` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1075993_2_14_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1075993_2_14_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1075993_2_14` (`explicit`)
  5. `http://example.org/cricketkg#over_1075993_2_14` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1075993_2` (`explicit`)
  6. `http://example.org/cricketkg#innings_1075993_2` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1075993` (`explicit`)
  7. `http://example.org/cricketkg#match_1075993` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_sharjah_cricket_stadium` (`explicit`)
- Source match IDs: 1075993
- Delivery URIs: http://example.org/cricketkg#delivery_1075993_2_14_1, http://example.org/cricketkg#delivery_1075993_2_4_6

### Supporting path to Sheikh Zayed Stadium, Abu Dhabi

- Relation status: `derived_by_explicit_path`
  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1168843_2_7_4_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1168843_2_7_4_1` — `http://example.org/cricketkg#dismissedBy` → `http://example.org/cricketkg#player_mohammad_ilyas` (`explicit`)
  3. `http://example.org/cricketkg#player_mohammad_ilyas` — `http://example.org/cricketkg#hasBowler` → `http://example.org/cricketkg#delivery_1168843_2_19_1` (`explicit`)
  4. `http://example.org/cricketkg#delivery_1168843_2_19_1` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1168843_2_19` (`explicit`)
  5. `http://example.org/cricketkg#over_1168843_2_19` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1168843_2` (`explicit`)
  6. `http://example.org/cricketkg#innings_1168843_2` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1168843` (`explicit`)
  7. `http://example.org/cricketkg#match_1168843` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_sheikh_zayed_stadium_abu_dhabi` (`explicit`)
- Source match IDs: 1168843
- Delivery URIs: http://example.org/cricketkg#delivery_1168843_2_19_1, http://example.org/cricketkg#delivery_1168843_2_7_4

### Event-specific dismissal provenance

This separate structured path uses match 1075988 and follows the dismissal’s own delivery.
Dismissed by: **Hasan Ali**

  1. `http://example.org/cricketkg#player_babar_azam` — `http://example.org/cricketkg#dismissedPlayer` → `http://example.org/cricketkg#dismissal_1075988_1_2_3_1` (`explicit`)
  2. `http://example.org/cricketkg#dismissal_1075988_1_2_3_1` — `http://example.org/cricketkg#hasDismissal` → `http://example.org/cricketkg#delivery_1075988_1_2_3` (`explicit`)
  3. `http://example.org/cricketkg#delivery_1075988_1_2_3` — `http://example.org/cricketkg#hasDelivery` → `http://example.org/cricketkg#over_1075988_1_2` (`explicit`)
  4. `http://example.org/cricketkg#over_1075988_1_2` — `http://example.org/cricketkg#hasOver` → `http://example.org/cricketkg#innings_1075988_1` (`explicit`)
  5. `http://example.org/cricketkg#innings_1075988_1` — `http://example.org/cricketkg#hasInnings` → `http://example.org/cricketkg#match_1075988` (`explicit`)
  6. `http://example.org/cricketkg#match_1075988` — `http://example.org/cricketkg#playedAtVenue` → `http://example.org/cricketkg#venue_dubai_international_cricket_stadium` (`explicit`)
- Dismissal delivery URI: http://example.org/cricketkg#delivery_1075988_1_2_3

