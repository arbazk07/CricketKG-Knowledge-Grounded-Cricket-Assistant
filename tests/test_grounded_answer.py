import unittest
from unittest.mock import patch
from application.answer_generator import NoEvidenceError, generate_answer
from application.context_builder import build_context
from application.retrieval import route_materialized_query
from application.llm_client import AnswerClient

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
        grouped_retrieval={**self.retrieval,'evidence':[
            {'evidence_id':'E0001','kind':'explicit_path'},
            {'evidence_id':'E0002','kind':'explicit_path'}]}
        grouped=generate_answer('Which venues?',grouped_retrieval,FakeClient('Dubai [E0001, E0002].'))
        self.assertTrue(grouped['citations_valid'])
        self.assertEqual(grouped['cited_evidence_ids'],['E0001','E0002'])
        invalid=generate_answer('Who won?',self.retrieval,FakeClient('Team A won [OTHER].'))
        self.assertFalse(invalid['citations_valid'])
        self.assertEqual(invalid['invalid_evidence_ids'],['OTHER'])
        mixed=generate_answer('Who won?',self.retrieval,FakeClient('Team A [Q03-R001, OTHER].'))
        self.assertFalse(mixed['citations_valid'])
        self.assertEqual(mixed['invalid_evidence_ids'],['OTHER'])

    def test_context_is_retrieved_evidence_only(self):
        context=build_context(self.retrieval)
        self.assertIn('Team A',context)
        self.assertNotIn('unretrieved secret',context)

    def test_query_routing(self):
        self.assertEqual(route_materialized_query('Who won the most matches?'),'03_match_winners')
        self.assertEqual(route_materialized_query("Which bowlers qualify as death-over specialists under the project's explicit rule?"),'12_inferred_death_over_specialists')
        self.assertEqual(route_materialized_query('What is the average first-innings score at each venue?'),'10_first_innings_score_by_venue')
        self.assertIsNone(route_materialized_query('Will it rain tomorrow?'))

    @patch.dict('os.environ', {'GEMINI_API_KEY':'unit-test-key','LLM_PROVIDER':'gemini','LLM_MODEL':'gemini-test-model'})
    @patch('google.genai.Client')
    def test_gemini_adapter_uses_same_configured_model_for_both_conditions(self, mock_client):
        mock_client.return_value.models.generate_content.return_value.text='Answer [Q03-R001]'
        client=AnswerClient()
        self.assertEqual(client.answer('Who won?'), 'Answer [Q03-R001]')
        self.assertEqual(client.answer('Who won?','{"evidence":[]}'), 'Answer [Q03-R001]')
        calls=mock_client.return_value.models.generate_content.call_args_list
        self.assertEqual([c.kwargs['model'] for c in calls], ['gemini-test-model','gemini-test-model'])
        self.assertEqual([c.kwargs['config'].temperature for c in calls], [0.0,0.0])
        self.assertNotEqual(calls[0].kwargs['config'].system_instruction,calls[1].kwargs['config'].system_instruction)

if __name__ == '__main__': unittest.main()
