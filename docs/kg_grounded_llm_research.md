# Milestone 3: KG-grounded answer interface

## Research basis

Retrieval-augmented generation combines a language model with retrieved non-parametric evidence. Lewis et al. describe this architecture and evaluate retrieval as a way to supply external knowledge to generation [1]. CricketKG applies that pattern to a course knowledge graph: deterministic local retrieval produces provenance-bearing evidence first, then the answer model sees only that evidence. This project does not claim to reproduce the paper's learned retriever or probabilistic RAG formulation.

The adapter supports OpenAI Responses API and Google's Gemini Developer API. Both receive the same configured model, deterministic temperature, and output-token cap for the two evaluation conditions; only the grounding instructions and supplied context differ. Gemini is the default for free-tier access. Google AI Studio currently lists `gemini-3.5-flash-lite` with free input and output tokens on its free tier, with changing rate limits; the pricing page says free-tier prompts may be used to improve Google's products [2]. The project only sends public, dataset-derived evidence, but account holders should review Google's terms before using the free tier. The Python SDK supports a system instruction plus `generate_content` [3]. OpenAI remains an optional provider; its API usage is billed separately from standard ChatGPT subscriptions except for currently eligible subscription credit benefits [4].

API credentials are loaded from the ignored local `.env` file or the process environment; no credentials are stored in the repository. Google's current AI Studio region list includes Pakistan [5]. Free model access, quotas, eligibility, and terms can change, so check the linked provider pages when setting up the project. Streamlit's official secrets guidance also recommends keeping credentials out of source control [6].

## Runtime flow

1. The user submits a question in `application/app.py`.
2. `CricketKGRetriever` routes supported natural-language patterns to either bounded traversal over the matching explicit match graph or an existing SPARQL result CSV. The CSV route retains its `.rq` provenance and labels the item as a materialized query result.
3. `build_context` serializes only the retrieved evidence, with a size limit.
4. The model is called only when evidence exists. The prompt directs it to answer only from supplied evidence and cite evidence IDs.
5. Citation validation checks each bracketed identifier against the retrieved IDs. A missing or unknown citation is surfaced for review; it is not silently repaired.

When retrieval finds no evidence, answer generation raises `NoEvidenceError` before any model client call. This is a simple evidence gate, not a guarantee against every model error. The model response can still be incomplete or misinterpret evidence; users can inspect the evidence cards and citation validation result.

## Planned comparison

`reasoning/evaluation/run_grounded_llm_comparison.py` defines ten original competency questions and supports paired calls to the same configured provider and model: (a) question-only baseline, and (b) retrieved evidence plus question. It records raw answers, retrieved evidence IDs, and grounded citation validity as JSON/CSV. It does not invent results when the API is unavailable. Because no local provider key was configured during implementation, the live model comparison and answer quality measurements remain pending. Unit tests use a fake client only to test gating and citation validation, not to claim model performance.

## Sources

[1] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” NeurIPS 2020. [Paper](https://arxiv.org/abs/2005.11401).

[2] Google, “Gemini Developer API pricing.” [Pricing and free tier](https://ai.google.dev/gemini-api/docs/pricing).

[3] Google, “Get started with the Gemini API.” [Official quickstart](https://ai.google.dev/gemini-api/docs/get-started).

[4] OpenAI, “Managing billing for ChatGPT and the API platform.” [Billing separation and eligible credits](https://help.openai.com/en/articles/9039756-managing-billing-for-chatgpt-and-the-api-platform).

[5] Google, “Available regions for Google AI Studio and Gemini API.” [Region list](https://ai.google.dev/gemini-api/docs/available-regions).

[6] Streamlit, “Secrets management.” [Documentation](https://docs.streamlit.io/develop/concepts/connections/secrets-management).

[7] OpenAI, “Create a response” API reference. [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create).
