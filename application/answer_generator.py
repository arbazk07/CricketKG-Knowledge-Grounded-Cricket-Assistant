"""Evidence-gated answer generation and citation validation."""
from __future__ import annotations
import re
import json
from typing import Any
from .context_builder import build_context

class NoEvidenceError(RuntimeError):
    pass

def generate_answer(question: str, retrieval: dict[str, Any], client: Any) -> dict[str, Any]:
    evidence = retrieval.get('evidence') or []
    if not retrieval.get('evidence_available') or not evidence:
        raise NoEvidenceError('No answer model call was made because CricketKG returned no supporting evidence.')
    context = build_context({**retrieval, 'question': question})
    answer = client.answer(question, context)
    allowed = {item['evidence_id'] for item in json.loads(context).get('evidence', [])}
    citation_groups = re.findall(r'\[([^\[\]]+)\]', answer)
    cited = {
        token.strip()
        for group in citation_groups
        for token in re.split(r'\s*(?:,|;)\s*|\s+and\s+', group)
        if token.strip()
    }
    invalid = sorted(cited - allowed)
    return {'answer': answer, 'citations_valid': bool(cited) and not invalid,
            'cited_evidence_ids': sorted(cited), 'invalid_evidence_ids': invalid,
            'evidence_count': len(evidence)}
