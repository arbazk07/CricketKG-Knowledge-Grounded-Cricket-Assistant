# Milestone 3: KG-grounded answer interface

## Research basis

Retrieval-augmented generation combines a language model with retrieved non-parametric evidence. Lewis et al. describe this architecture and evaluate retrieval as a way to supply external knowledge to generation [1]. CricketKG applies that pattern to a course knowledge graph: deterministic local retrieval produces provenance-bearing evidence first, then the answer model sees only that evidence. This project does not claim to reproduce the paper's learned retriever or probabilistic RAG formulation.

The implementation calls the OpenAI Responses API with separate instructions and question-plus-evidence input [2]. The Python SDK exposes the response text through `output_text`. API credentials are read by the SDK from `OPENAI_API_KEY`; they are not stored in the repository. Streamlit's official secrets guidance also recommends keeping credentials out of source control [3].

## Runtime flow

1. The user submits a question in `application/app.py`.
2. `CricketKGRetriever` routes supported natural-language patterns to either bounded traversal over the matching explicit match graph or an existing SPARQL result CSV. The CSV route retains its `.rq` provenance and labels the item as a materialized query result.
3. `build_context` serializes only the retrieved evidence, with a size limit.
4. The model is called only when evidence exists. The prompt directs it to answer only from supplied evidence and cite evidence IDs.
5. Citation validation checks each bracketed identifier against the retrieved IDs. A missing or unknown citation is surfaced for review; it is not silently repaired.

When retrieval finds no evidence, answer generation raises `NoEvidenceError` before any model client call. This is a simple evidence gate, not a guarantee against every model error. The model response can still be incomplete or misinterpret evidence; users can inspect the evidence cards and citation validation result.

## Planned comparison

`reasoning/evaluation/run_grounded_llm_comparison.py` defines ten representative questions and supports paired calls to the same configured model: (a) question-only baseline, and (b) retrieved evidence plus question. It records raw answers, retrieved evidence IDs, and grounded citation validity as JSON/CSV. It does not invent results when the API is unavailable. Because no local `OPENAI_API_KEY` was configured during implementation, the live model comparison and answer quality measurements remain pending. Unit tests use a fake client only to test gating and citation validation, not to claim model performance.

## Sources

[1] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” NeurIPS 2020. [Paper](https://arxiv.org/abs/2005.11401).

[2] OpenAI, “Create a response” API reference and text generation guide. [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create); [Text generation](https://developers.openai.com/api/docs/guides/text?lang=python).

[3] Streamlit, “Secrets management.” [Documentation](https://docs.streamlit.io/develop/concepts/connections/secrets-management).
