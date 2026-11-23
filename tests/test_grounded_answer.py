import unittest
from application.answer_generator import NoEvidenceError, generate_answer
from application.context_builder import build_context
from application.retrieval import route_materialized_query

class FakeClient:
    def __init__(self, answer): self.answer_text, self.calls = answer, 0
    def answer(self, question, evidence_context):
        self.calls += 1
        self.context = evidence_context
        return self.answer_text

class GroundedAnswerTests(unittest.TestCase):
    def setUp(self):
        self.retrieval = {'question':'Who won?', 'evidence_available':True, 'route':'03_match_winners',
            'evidence':[{'evidence_id':'Q03-R001','kind':'materialized_sparql_result','row':{'winner':'Team A'}}]}

    def test_no_evidence_never_calls_model(self):
        client=FakeClient('should not run')
        with self.assertRaises(NoEvidenceError):
            generate_answer('Who won?', {'evidence_available':False,'evidence':[]}, client)
        self.assertEqual(client.calls, 0)

    def test_rejects_unknown_citation(self):
        result=generate_answer('Who won?',self.retrieval,FakeClient('Team A won [Q03-R001].'))
        self.assertTrue(result['citations_valid'])
        invalid=generate_answer('Who won?',self.retrieval,FakeClient('Team A won [OTHER].'))
        self.assertFalse(invalid['citations_valid'])
        self.assertEqual(invalid['invalid_evidence_ids'],['OTHER'])

    def test_context_is_retrieved_evidence_only(self):
        context=build_context(self.retrieval)
        self.assertIn('Team A',context)
        self.assertNotIn('unretrieved secret',context)

    def test_query_routing(self):
        self.assertEqual(route_materialized_query('Who won the most matches?'),'03_match_winners')
        self.assertEqual(route_materialized_query('What is the average first-innings score at each venue?'),'10_first_innings_score_by_venue')
        self.assertIsNone(route_materialized_query('Will it rain tomorrow?'))

if __name__ == '__main__': unittest.main()
