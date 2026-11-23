# Modern knowledge graph reasoning research

## Selected approach

CricketKG uses Option C: bounded multi-hop knowledge graph reasoning. The component searches for connected evidence paths between a named starting entity and a requested target type. Each edge is an RDF triple from the graph; the multi-hop connection is derived by traversing those explicit edges. The reasoner does not predict a missing relationship or write a new triple.

This design follows the central path-based idea used in knowledge base reasoning: a relation between entities can be supported by a sequence of labeled edges. Lao and Cohen describe path-constrained random walks and learned weights over relation-label sequences for relational retrieval [1]. MINERVA learns a policy that walks a knowledge graph to answer a query when one entity and a target relation are known [2]. CricketKG adopts the inspectable path idea but does not claim to implement PRA or MINERVA: it uses exact predicate-constrained breadth-first search and simple-path enumeration, with no learned weights, random-walk probabilities, reinforcement-learning policy, or link prediction.

The search accepts a structured `ReasoningRequest` with start IRI, optional target class, minimum and maximum hop count, predicate constraints, and a result cap. A required predicate sequence narrows traversal when the question has a known relation pattern. Otherwise bounded BFS explores only an explicit allowed predicate set. Nodes cannot repeat within a returned path, avoiding circular explanations. The engine returns each intermediate node, traversal direction, stored predicate triple, path status, delivery URI and source match ID. Every returned edge is checked against the graph. A missing path produces an empty result.

For natural-language-derived requests, a small deterministic planner resolves a known entity label, identifies a target type from question terms, and selects a bounded predicate family based on the entity type and intent words. Ambiguous or unknown labels fail closed. This planner is a lightweight intent mapper, not an LLM or a general natural-language parser; the structured request API is the reliable interface for the application.

## Why it fits CricketKG

The graph models PSL facts as explicit entity relationships, and the project already includes match-level chunks to keep execution within modest memory limits. A path result can therefore show how a team leads to a match and venue, or how a batter connects through a dismissal, bowler, match and venue. Path edges retain the actual RDF predicates, and match/delivery identifiers make it possible to inspect the source event. This meets the project's explainability requirement with methods the team can reproduce and defend.

SPARQL 1.1 property paths provide a standard way to express predicate sequences and inverse edges. The evaluation script builds an independent SPARQL basic graph pattern for each fixed path pattern and compares endpoint sets after excluding cyclic walks, matching the reasoner's simple-path definition [3].

## Evaluation method

Five representative requests use 2, 3, 2, 4 and 7 hops. Evaluation checks (1) whether every path edge is an explicit RDF triple, (2) whether delivery and match references resolve to the source archive, (3) endpoint precision and recall against the independent SPARQL pattern, (4) completeness without hitting the configured result cap, and (5) search time. Search time records only reasoner traversal time; it excludes chunk parsing and SPARQL oracle execution.

The measured outputs are stored in `reasoning/evaluation/representative_outputs.json` and `reasoning/evaluation/multihop_metrics.csv`. These contain the actual question, complete path nodes and predicates, endpoint labels, source IDs, event delivery URIs and evaluation results.

| ID | Hops | Paths | Unique answers | SPARQL oracle endpoints | Precision / recall | Search seconds |
|---|---:|---:|---:|---:|---:|---:|
| MH-01 | 2 | 114 | 8 | 8 | 1.00 / 1.00 | 0.008186 |
| MH-02 | 3 | 94 | 8 | 8 | 1.00 / 1.00 | 0.008165 |
| MH-03 | 2 | 59 | 6 | 6 | 1.00 / 1.00 | 0.004478 |
| MH-04 | 4 | 605 | 211 | 211 | 1.00 / 1.00 | 0.027158 |
| MH-05 | 7 | 2,136 | 8 | 8 | 1.00 / 1.00 | 0.174546 |

The output validator checked all 3,008 saved paths: each edge exists in the match RDF graph, every source match ID is present in the Cricsheet archive, and every listed delivery URI is present in its source match JSON. The natural-language-derived request planner was also run on MH-01 and returned the same eight venues through 114 two-hop paths.

## Limitations

- The search is bounded and predicate constrained. A relevant route longer than the configured maximum or outside the allowed predicates is not found.
- The natural-language planner uses literal label matching and a small intent map. It can fail on aliases, misspellings, ambiguous names or unfamiliar phrasing; the application should expose entity selection and structured query controls.
- Simple-path enumeration can grow quickly with branching. The result cap prevents unbounded output and reports truncation; the selected evaluation cases did not hit it.
- The current chunked runner searches within each match graph and merges endpoints and paths. This preserves event provenance and selected question patterns, but it does not implicitly join an intermediate fact found in one match chunk to a later fact found only in a different chunk.
- The current component derives connected-path answers only. It does not rank unseen links or establish causal or predictive cricket claims.

## References

[1] N. Lao and W. W. Cohen, “Relational retrieval using a combination of path-constrained random walks,” *Machine Learning*, vol. 81, pp. 53–67, 2010. DOI: [10.1007/s10994-010-5205-8](https://doi.org/10.1007/s10994-010-5205-8). This work informed the use of relation-labeled paths as reasoning evidence and the importance of bounding path exploration. Its learned random-walk ranking is not implemented in CricketKG.

[2] R. Das, S. Dhuliawala, M. Zaheer, and A. McCallum, “Go for a Walk and Arrive at the Answer: Reasoning Over Paths in Knowledge Bases using Reinforcement Learning,” *International Conference on Learning Representations (ICLR)*, 2018. [arXiv:1711.05851](https://arxiv.org/abs/1711.05851). MINERVA informed the comparison with query-conditioned graph traversal and the need to expose the route used. CricketKG does not train a reinforcement-learning agent.

[3] W3C, “SPARQL 1.1 Query Language,” W3C Recommendation, 2013, [https://www.w3.org/TR/sparql11-query/](https://www.w3.org/TR/sparql11-query/). The property-path syntax, including sequence and inverse path patterns, informed the independent SPARQL endpoint oracle used to evaluate the path engine.
