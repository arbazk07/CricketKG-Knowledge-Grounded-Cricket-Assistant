"""Bounded, predicate-constrained RDF path search with source provenance."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef

CKG = Namespace("http://example.org/cricketkg#")


@dataclass(frozen=True)
class PredicateStep:
    predicate: URIRef
    direction: str = "forward"

    def __post_init__(self):
        if self.direction not in {"forward", "inverse"}:
            raise ValueError("direction must be 'forward' or 'inverse'")


@dataclass(frozen=True)
class ReasoningRequest:
    start: URIRef
    target_type: URIRef | None = None
    min_hops: int = 1
    max_hops: int = 4
    allowed_predicates: tuple[URIRef, ...] = ()
    required_steps: tuple[PredicateStep, ...] = ()
    max_paths: int = 5000

    def __post_init__(self):
        if self.min_hops < 1 or self.max_hops < self.min_hops:
            raise ValueError("require 1 <= min_hops <= max_hops")
        if self.required_steps and not (self.min_hops <= len(self.required_steps) <= self.max_hops):
            raise ValueError("required_steps length must be within the hop bounds")
        if self.max_paths < 1:
            raise ValueError("max_paths must be positive")
        if not self.required_steps and not self.allowed_predicates:
            raise ValueError("provide allowed_predicates or required_steps to bound traversal")


@dataclass(frozen=True)
class PathEdge:
    source: URIRef
    predicate: URIRef
    target: URIRef
    direction: str
    stored_subject: URIRef
    stored_object: URIRef
    fact_status: str = "explicit"

    def triple_is_stored(self, graph: Graph) -> bool:
        return (self.stored_subject, self.predicate, self.stored_object) in graph


@dataclass(frozen=True)
class ReasoningPath:
    start: URIRef
    end: URIRef
    nodes: tuple[URIRef, ...]
    edges: tuple[PathEdge, ...]
    source_match_ids: tuple[str, ...]
    delivery_uris: tuple[str, ...]
    relation_status: str

    def to_dict(self, labels: dict[URIRef, str] | None = None) -> dict:
        labels = labels or {}
        return {
            "start": {"uri": str(self.start), "label": labels.get(self.start, str(self.start))},
            "end": {"uri": str(self.end), "label": labels.get(self.end, str(self.end))},
            "hops": len(self.edges),
            "relation_status": self.relation_status,
            "nodes": [{"uri": str(node), "label": labels.get(node, str(node))} for node in self.nodes],
            "edges": [
                {
                    "source": str(edge.source),
                    "predicate": str(edge.predicate),
                    "target": str(edge.target),
                    "direction": edge.direction,
                    "stored_triple": [str(edge.stored_subject), str(edge.predicate), str(edge.stored_object)],
                    "fact_status": edge.fact_status,
                }
                for edge in self.edges
            ],
            "source_match_ids": list(self.source_match_ids),
            "delivery_uris": list(self.delivery_uris),
        }


@dataclass
class SearchResult:
    request: ReasoningRequest
    paths: list[ReasoningPath]
    truncated: bool = False

    def to_dict(self, labels: dict[URIRef, str] | None = None) -> dict:
        return {
            "start_uri": str(self.request.start),
            "min_hops": self.request.min_hops,
            "max_hops": self.request.max_hops,
            "target_type": str(self.request.target_type) if self.request.target_type else None,
            "path_count": len(self.paths),
            "truncated": self.truncated,
            "paths": [path.to_dict(labels) for path in self.paths],
        }


class BoundedPathReasoner:
    """Enumerate valid graph paths without asserting unobserved RDF triples.

    `required_steps` constrains each hop position. Otherwise, bounded BFS explores
    only `allowed_predicates`, in both forward and inverse directions.
    """

    def search(self, graph: Graph, request: ReasoningRequest) -> SearchResult:
        if request.required_steps:
            return self._search_sequence(graph, request)
        return self._search_bfs(graph, request)

    @staticmethod
    def _neighbors(graph: Graph, node: URIRef, predicate: URIRef) -> Iterable[tuple[URIRef, str, URIRef, URIRef]]:
        for target in graph.objects(node, predicate):
            if isinstance(target, URIRef):
                yield target, "forward", node, target
        for source in graph.subjects(predicate, node):
            if isinstance(source, URIRef):
                yield source, "inverse", source, node

    @staticmethod
    def _is_target(graph: Graph, node: URIRef, target_type: URIRef | None) -> bool:
        return target_type is None or (node, RDF.type, target_type) in graph

    @staticmethod
    def _as_path(graph: Graph, start: URIRef, nodes: tuple[URIRef, ...], edges: tuple[PathEdge, ...]) -> ReasoningPath:
        mids = sorted({str(value) for value in graph.objects(None, CKG.sourceMatchId) if isinstance(value, Literal)})
        deliveries = {node for node in nodes if str(node).split("#")[-1].startswith("delivery_")}
        for node in nodes:
            if (node,RDF.type,CKG.Dismissal) in graph:
                deliveries.update(graph.subjects(CKG.hasDismissal,node))
        deliveries = sorted(map(str,deliveries))
        return ReasoningPath(
            start=start,
            end=nodes[-1],
            nodes=nodes,
            edges=edges,
            source_match_ids=tuple(mids),
            delivery_uris=tuple(deliveries),
            relation_status="direct" if len(edges) == 1 else "derived_by_explicit_path",
        )

    def _search_sequence(self, graph: Graph, request: ReasoningRequest) -> SearchResult:
        states=[(request.start,(request.start,),tuple())]
        truncated=False
        for step in request.required_steps:
            next_states=[]
            for node,nodes,edges in states:
                for target,direction,subject,obj in self._neighbors(graph,node,step.predicate):
                    if direction!=step.direction or target in nodes: continue
                    edge=PathEdge(node,step.predicate,target,direction,subject,obj)
                    next_states.append((target,nodes+(target,),edges+(edge,)))
                    if len(next_states)>=request.max_paths:
                        truncated=True; break
                if truncated: break
            states=next_states
            if not states: break
        paths=[self._as_path(graph,request.start,nodes,edges) for end,nodes,edges in states if self._is_target(graph,end,request.target_type)]
        return SearchResult(request,paths,truncated)

    def _search_bfs(self, graph: Graph, request: ReasoningRequest) -> SearchResult:
        allowed=set(request.allowed_predicates)
        queue=deque([(request.start,(request.start,),tuple())])
        paths=[]; truncated=False
        while queue:
            node,nodes,edges=queue.popleft()
            depth=len(edges)
            if request.min_hops<=depth<=request.max_hops and self._is_target(graph,node,request.target_type):
                paths.append(self._as_path(graph,request.start,nodes,edges))
                if len(paths)>=request.max_paths:
                    truncated=bool(queue); break
            if depth>=request.max_hops: continue
            for predicate in sorted(allowed,key=str):
                for target,direction,subject,obj in self._neighbors(graph,node,predicate):
                    if target in nodes: continue
                    edge=PathEdge(node,predicate,target,direction,subject,obj)
                    queue.append((target,nodes+(target,),edges+(edge,)))
        return SearchResult(request,paths,truncated)


def label_index(graph: Graph) -> dict[URIRef,str]:
    return {subject:str(label) for subject,label in graph.subject_objects(RDFS.label) if isinstance(subject,URIRef)}


def resolve_label(graph: Graph, label: str) -> URIRef:
    wanted=label.casefold().strip()
    matches={subject for subject,value in graph.subject_objects(RDFS.label) if isinstance(subject,URIRef) and str(value).casefold().strip()==wanted}
    if not matches: raise LookupError(f"Entity label not found: {label}")
    if len(matches)>1: raise ValueError(f"Entity label is ambiguous: {label}")
    return next(iter(matches))


def corpus_paths(chunks: Iterable[Path], request_factory, reasoner: BoundedPathReasoner | None = None):
    """Run a graph-specific request against each match graph, preserving provenance."""
    from rdflib import Graph
    reasoner=reasoner or BoundedPathReasoner()
    for chunk in chunks:
        graph=Graph(); graph.parse(chunk,format="turtle")
        request=request_factory(graph)
        if request is None: continue
        result=reasoner.search(graph,request)
        labels=label_index(graph)
        for path in result.paths:
            yield path,labels,graph,chunk


def natural_language_target_type(question: str) -> URIRef | None:
    text=question.casefold()
    options=(
        (("venue","venues","ground"),CKG.Venue),
        (("bowler","bowlers"),CKG.Bowler),
        (("batter","batters"),CKG.Batter),
        (("team","teams","opponent","opponents"),CKG.Team),
        (("match","matches"),CKG.Match),
        (("player","players"),CKG.Player),
    )
    for words,kind in options:
        if any(word in text for word in words): return kind
    return None


def find_mentioned_entity(question: str, labels: Iterable[str]) -> str:
    text=question.casefold()
    matches=[label for label in labels if label.casefold() in text]
    if not matches: raise LookupError("Question does not mention a known graph entity")
    longest=max(len(label) for label in matches)
    winners=sorted({label for label in matches if len(label)==longest})
    if len(winners)>1: raise ValueError(f"Question entity is ambiguous: {winners}")
    return winners[0]


def request_from_question(graph: Graph, question: str, max_hops: int = 4) -> ReasoningRequest:
    """Derive a conservative, predicate-bounded request from a simple NL question.

    Entity matching is label-based and ambiguity fails closed. The planner selects
    predicate families from the entity/target types and relation words; it never
    creates answer entities or facts.
    """
    labels=label_index(graph)
    start_label=find_mentioned_entity(question,labels.values())
    start=resolve_label(graph,start_label)
    target_type=natural_language_target_type(question)
    text=question.casefold()
    start_types=set(graph.objects(start,RDF.type))
    resolved_max_hops=max_hops
    if any(word in text for word in ("dismiss", "dismissal", "dismissed")):
        allowed=(CKG.dismissedPlayer,CKG.dismissedBy,CKG.hasDismissal,CKG.hasBowler,
                 CKG.hasDelivery,CKG.hasOver,CKG.hasInnings,CKG.playedAtVenue)
        if target_type==CKG.Venue: resolved_max_hops=max(max_hops,7)
    elif target_type==CKG.Venue and CKG.Team in start_types:
        allowed=(CKG.participatedIn,CKG.playedAtVenue)
    elif target_type==CKG.Venue and (CKG.Player in start_types or CKG.Batter in start_types or CKG.Bowler in start_types):
        allowed=(CKG.memberOf,CKG.participatedIn,CKG.playedAtVenue)
    elif target_type==CKG.Team and CKG.Venue in start_types:
        allowed=(CKG.playedAtVenue,CKG.winner,CKG.participatedIn)
    elif target_type==CKG.Team and (CKG.Player in start_types or CKG.Batter in start_types or CKG.Bowler in start_types):
        allowed=(CKG.memberOf,CKG.participatedIn,CKG.winner)
    else:
        allowed=(CKG.memberOf,CKG.participatedIn,CKG.playedAtVenue,CKG.winner,
                 CKG.hasInnings,CKG.hasOver,CKG.hasDelivery,CKG.hasBowler,
                 CKG.hasStriker,CKG.hasDismissal,CKG.dismissedBy,CKG.dismissedPlayer)
    return ReasoningRequest(start=start,target_type=target_type,min_hops=1,max_hops=resolved_max_hops,allowed_predicates=allowed)
