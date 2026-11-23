"""OpenAI Responses API adapter. Credentials are read only from the environment."""
from __future__ import annotations
import os

INSTRUCTIONS = """Answer the user's cricket question using only the supplied CricketKG evidence.
Do not add facts from memory or invent missing values. If evidence is insufficient, say so.
Support every factual claim with one or more exact evidence IDs in square brackets, such as [E0001] or [Q03-R001].
Keep the answer concise. Evidence may be explicit graph paths or materialized SPARQL rows; do not claim a derived path is one explicit triple."""

class OpenAIAnswerClient:
    def __init__(self, model: str | None = None):
        if not os.getenv('OPENAI_API_KEY'):
            raise RuntimeError('OPENAI_API_KEY is not configured in this local environment.')
        self.model = model or os.getenv('OPENAI_MODEL', 'gpt-4.1-mini')

    def answer(self, question: str, evidence_context: str) -> str:
        from openai import OpenAI
        client = OpenAI()
        response = client.responses.create(
            model=self.model,
            instructions=INSTRUCTIONS,
            input=f'Question: {question}\n\nRetrieved evidence JSON:\n{evidence_context}',
            max_output_tokens=700,
        )
        return response.output_text.strip()
