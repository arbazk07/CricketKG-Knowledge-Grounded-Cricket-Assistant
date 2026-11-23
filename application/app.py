"""Streamlit interface for query-time CricketKG retrieval and grounded answers."""
from __future__ import annotations
import json
import streamlit as st
from application.answer_generator import generate_answer
from application.llm_client import OpenAIAnswerClient
from application.retrieval import CricketKGRetriever

st.set_page_config(page_title='CricketKG Assistant', page_icon='🏏', layout='wide')
st.title('CricketKG: Knowledge-Grounded Cricket Assistant')
st.caption('Answers are gated by retrieved project evidence and show their source paths or SPARQL rows.')

@st.cache_resource
def get_retriever():
    return CricketKGRetriever()

with st.form('question_form'):
    question = st.text_input('Ask a question about the Pakistan Super League graph', placeholder='Which venues hosted Karachi Kings matches?')
    submitted = st.form_submit_button('Retrieve evidence and answer')

if submitted:
    if not question.strip():
        st.warning('Enter a question first.')
    else:
        try:
            retrieval = get_retriever().retrieve(question)
            st.subheader('Retrieved evidence')
            st.write(f"Route: `{retrieval.get('route') or retrieval.get('reason')}` · {len(retrieval['evidence'])} evidence items")
            if retrieval.get('truncated'):
                st.info('The evidence list was capped. The answer uses the displayed retrieved subset.')
            st.caption(retrieval.get('retrieval_note', ''))
            if not retrieval['evidence']:
                st.info('No answer was generated because no supporting evidence was retrieved.')
            else:
                for item in retrieval['evidence']:
                    with st.expander(f"{item['evidence_id']} · {item['kind']}"):
                        st.json(item)
                try:
                    client = OpenAIAnswerClient()
                except RuntimeError as exc:
                    st.warning(f'{exc} Set OPENAI_API_KEY locally to enable answer generation. Evidence retrieval is working.')
                else:
                    result = generate_answer(question, retrieval, client)
                    st.subheader('Grounded answer')
                    st.write(result['answer'])
                    if result['citations_valid']:
                        st.success('All answer citations match retrieved evidence IDs.')
                    else:
                        st.error(f"Citation validation failed. Unknown IDs: {result['invalid_evidence_ids']}; answer must be reviewed.")
            with st.expander('Retrieval record'):
                st.code(json.dumps(retrieval, ensure_ascii=False, indent=2), language='json')
        except Exception as exc:
            st.error(f'Retrieval failed: {type(exc).__name__}: {exc}')
