import unittest

from rdflib import Graph, Literal, RDF, RDFS, URIRef

from reasoning.multi_hop.reasoner import (
    BoundedPathReasoner, CKG, PredicateStep, ReasoningRequest,
    request_from_question, resolve_label,
)


class BoundedPathReasonerTests(unittest.TestCase):
    def setUp(self):
        self.g=Graph()
        self.a=URIRef('urn:test:player-a'); self.b=URIRef('urn:test:team-a')
        self.c=URIRef('urn:test:match-a'); self.d=URIRef('urn:test:venue-a')
        self.e=URIRef('urn:test:player-b'); self.f=URIRef('urn:test:team-b')
        self.g.add((self.a,RDFS.label,Literal('Player A')))
        self.g.add((self.b,RDFS.label,Literal('Team A'))); self.g.add((self.f,RDFS.label,Literal('Team B')))
        self.g.add((self.d,RDFS.label,Literal('Venue A')))
        self.g.add((self.a,RDF.type,CKG.Player)); self.g.add((self.b,RDF.type,CKG.Team)); self.g.add((self.f,RDF.type,CKG.Team))
        self.g.add((self.c,RDF.type,CKG.Match))
        self.g.add((self.d,RDF.type,CKG.Venue)); self.g.add((self.e,RDF.type,CKG.Player))
        self.g.add((self.e,RDFS.label,Literal('Player B')))
        self.g.add((self.a,CKG.memberOf,self.b))
        self.g.add((self.c,CKG.participatedIn,self.b))
        self.g.add((self.c,CKG.playedAtVenue,self.d))
        self.g.add((self.c,CKG.winner,self.f))
        self.g.add((self.e,CKG.memberOf,self.f))
        self.reasoner=BoundedPathReasoner()

    def test_exact_two_hop_path_and_explicit_provenance(self):
        req=ReasoningRequest(self.a,CKG.Match,2,2,required_steps=(
            PredicateStep(CKG.memberOf),PredicateStep(CKG.participatedIn,'inverse'),
        ))
        result=self.reasoner.search(self.g,req)
        self.assertEqual({p.end for p in result.paths},{self.c})
        self.assertTrue(all(e.triple_is_stored(self.g) for e in result.paths[0].edges))
        self.assertEqual(result.paths[0].relation_status,'derived_by_explicit_path')

    def test_three_hop_path(self):
        req=ReasoningRequest(self.a,CKG.Venue,3,3,required_steps=(
            PredicateStep(CKG.memberOf),PredicateStep(CKG.participatedIn,'inverse'),PredicateStep(CKG.playedAtVenue),
        ))
        self.assertEqual([p.end for p in self.reasoner.search(self.g,req).paths],[self.d])

    def test_four_hop_path_returns_intermediate_entities(self):
        req=ReasoningRequest(self.a,CKG.Player,4,4,required_steps=(
            PredicateStep(CKG.memberOf),PredicateStep(CKG.participatedIn,'inverse'),
            PredicateStep(CKG.winner),PredicateStep(CKG.memberOf,'inverse'),
        ))
        result=self.reasoner.search(self.g,req)
        self.assertIn(self.e,{p.end for p in result.paths})
        self.assertEqual(len(next(p for p in result.paths if p.end==self.e).nodes),5)

    def test_missing_path_returns_no_facts(self):
        missing=URIRef('urn:test:unknown')
        req=ReasoningRequest(missing,CKG.Venue,1,2,allowed_predicates=(CKG.playedAtVenue,))
        self.assertEqual(self.reasoner.search(self.g,req).paths,[])

    def test_simple_paths_do_not_repeat_nodes(self):
        req=ReasoningRequest(self.a,CKG.Player,4,4,required_steps=(
            PredicateStep(CKG.memberOf),PredicateStep(CKG.participatedIn,'inverse'),
            PredicateStep(CKG.winner),PredicateStep(CKG.memberOf,'inverse'),
        ))
        for path in self.reasoner.search(self.g,req).paths:
            self.assertEqual(len(path.nodes),len(set(path.nodes)))

    def test_natural_language_request_resolves_entity_and_target_type(self):
        req=request_from_question(self.g,'Which venues hosted Player A matches?')
        self.assertEqual(req.start,resolve_label(self.g,'Player A'))
        self.assertEqual(req.target_type,CKG.Venue)
        self.assertTrue(req.allowed_predicates)

    def test_dismissal_question_allows_full_venue_provenance_path(self):
        req=request_from_question(self.g,'At which venues did a dismissal involve Player A?')
        self.assertEqual(req.target_type,CKG.Venue)
        self.assertGreaterEqual(req.max_hops,7)


if __name__=='__main__': unittest.main()
