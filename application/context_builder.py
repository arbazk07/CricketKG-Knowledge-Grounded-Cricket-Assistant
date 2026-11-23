"""Compact, auditable evidence context for the answer model."""
from __future__ import annotations
import json
from typing import Any

def build_context(retrieval: dict[str, Any], max_chars: int = 18000) -> str:
    """Serialize only retrieved facts; report omitted evidence when context is capped."""
    payload = {
        'question': retrieval.get('question'),
        'route': retrieval.get('route'),
        'evidence': list(retrieval.get('evidence', [])),
        'retrieval_note': retrieval.get('retrieval_note'),
        'truncated': retrieval.get('truncated', False),
    }
    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if len(text) <= max_chars:
        return text
    evidence = payload['evidence']
    while evidence and len(text) > max_chars:
        evidence.pop()
        payload['context_truncated'] = True
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    if len(text) > max_chars:
        raise ValueError('Question and retrieval metadata exceed the context limit.')
    return text
