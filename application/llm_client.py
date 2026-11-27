"""Provider adapter for evidence-grounded answers and matched baselines."""
from __future__ import annotations
import os
from pathlib import Path

# Load a private local .env when present; .env is excluded from Git.
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[1] / '.env')
except ImportError:
    pass

GROUNDED_INSTRUCTIONS = """Answer the user's cricket question using only the supplied CricketKG evidence.
Do not add facts from memory or invent missing values. If evidence is insufficient, say so.
Support every factual claim with one or more exact evidence IDs in square brackets, such as [E0001] or [Q03-R001].
Keep the answer concise. Evidence may be explicit graph paths or materialized SPARQL rows; do not claim a derived path is one explicit triple."""
BASELINE_INSTRUCTIONS = "Answer the user's cricket question concisely. Do not claim to have consulted a dataset or knowledge graph."

class AnswerClient:
    """One configured provider/model shared by both evaluation conditions."""
    def __init__(self, provider: str | None = None, model: str | None = None):
        self.provider = (provider or os.getenv('LLM_PROVIDER', 'gemini')).strip().casefold()
        self.model = model or os.getenv('LLM_MODEL') or (
            'gemini-3.5-flash-lite' if self.provider == 'gemini' else 'gpt-4.1-mini')
        key_name = {'gemini':'GEMINI_API_KEY','openai':'OPENAI_API_KEY'}.get(self.provider)
        if not key_name:
            raise RuntimeError("LLM_PROVIDER must be 'gemini' or 'openai'.")
        if not os.getenv(key_name):
            raise RuntimeError(f'{key_name} is not configured in the local environment or .env file.')

    def answer(self, question: str, evidence_context: str | None = None) -> str:
        instructions = GROUNDED_INSTRUCTIONS if evidence_context else BASELINE_INSTRUCTIONS
        prompt = f'Question: {question}'
        if evidence_context:
            prompt += f'\n\nRetrieved evidence JSON:\n{evidence_context}'
        if self.provider == 'gemini':
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=os.environ['GEMINI_API_KEY'])
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=instructions,
                    temperature=0.0,
                    max_output_tokens=700,
                ),
            )
            if not response.text:
                raise RuntimeError('Gemini returned no text response.')
            return response.text.strip()
        from openai import OpenAI
        client = OpenAI(api_key=os.environ['OPENAI_API_KEY'])
        response = client.responses.create(
            model=self.model,
            instructions=instructions,
            input=prompt,
            temperature=0.0,
            max_output_tokens=700,
        )
        return response.output_text.strip()
