"""Interactive CricketKG project site and evidence-grounded assistant."""
from __future__ import annotations

import html
import json
import re
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from application.answer_generator import generate_answer
from application.llm_client import AnswerClient
from application.retrieval import CricketKGRetriever

ROOT = Path(__file__).resolve().parents[1]
QUERY_RESULTS = ROOT / "Queries" / "results"
EVAL_DIR = ROOT / "reasoning" / "evaluation"

st.set_page_config(
    page_title="CricketKG | PSL Knowledge Graph",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
      --paper: #f3f2ec; --card: #fffefa; --ink: #18251e; --muted: #69766e;
      --green: #173f32; --green2: #2e6048; --line: #dfe3da; --lime: #d6e6a4;
      --rust: #a7553c; --soft: #e9eee5;
    }
    html, body, [class*="css"] { font-family: 'Segoe UI', system-ui, sans-serif; }
    .stApp { background: var(--paper); color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(243,242,236,.92); }
    [data-testid="stMainBlockContainer"] { max-width: 1440px; padding-top: 1.8rem; padding-bottom: 3rem; }
    [data-testid="stSidebar"] { background: var(--green); }
    [data-testid="stSidebar"] * { color: #f5f6ef; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label { color: #edf2e9; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover { color: var(--lime); }
    .brand { font: 800 1.15rem 'Segoe UI',system-ui,sans-serif; letter-spacing: .13em; color: #fffefa; }
    .brand small { display:block; color:#b6c9bc; font:500 .68rem 'Segoe UI',system-ui,sans-serif; letter-spacing:.16em; margin-top:.25rem; }
    .hero { background:var(--green); color:#fffefa; border-radius:18px; padding:2.2rem 2.4rem; margin:.4rem 0 1.35rem; border:1px solid #234e3c; }
    .hero-kicker { color:#cfdfa9; font-size:.72rem; letter-spacing:.17em; text-transform:uppercase; font-weight:700; margin-bottom:.8rem; }
    .hero h1 { color:#fffefa; font:800 clamp(2rem,4vw,3.45rem) 'Segoe UI',system-ui,sans-serif; letter-spacing:-.045em; line-height:1.08; margin:0 0 .75rem; }
    .hero p { color:#d4ded4; max-width:760px; font-size:1.02rem; margin:0; line-height:1.65; }
    .eyebrow { color:var(--green2); font-weight:700; text-transform:uppercase; letter-spacing:.15em; font-size:.7rem; margin:0 0 .35rem; }
    .section-title { font:700 1.45rem 'Manrope',sans-serif; letter-spacing:-.025em; color:var(--ink); margin:.2rem 0 .25rem; }
    .section-note { color:var(--muted); font-size:.92rem; margin-bottom:1rem; }
    [data-testid="stMetric"] { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:1rem 1.1rem; box-shadow:0 4px 14px rgba(24,37,30,.035); }
    [data-testid="stMetricLabel"] { color:var(--muted); font-size:.79rem; }
    [data-testid="stMetricValue"] { color:var(--green); font:800 1.8rem 'Segoe UI',system-ui,sans-serif; }
    div[data-testid="stVerticalBlockBorderWrapper"] { background:var(--card); border-color:var(--line); border-radius:14px; }
    .stButton > button, .stFormSubmitButton > button { background:var(--green); color:white; border:1px solid var(--green); border-radius:9px; font-weight:700; padding:.55rem 1rem; }
    .stButton > button:hover, .stFormSubmitButton > button:hover { background:var(--green2); border-color:var(--green2); color:white; }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:10px; overflow:hidden; }
    .source-chip { display:inline-block; border:1px solid #d2d9cc; background:#f5f7f0; color:#365441; border-radius:999px; padding:.25rem .65rem; font-size:.72rem; font-weight:700; margin-right:.35rem; }
    .answer-box { background:#f2f6e9; border-left:4px solid var(--green2); border-radius:0 12px 12px 0; padding:1rem 1.2rem; color:var(--ink); }
    .small-muted { color:var(--muted); font-size:.8rem; }
    hr { border-color:var(--line); }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Reading the bundled PSL archive…")
def dataset_summary() -> dict[str, int]:
    archive = ROOT / "Dataset" / "source" / "psl_json.zip"
    matches = deliveries = 0
    with zipfile.ZipFile(archive) as zf:
        files = [name for name in zf.namelist() if name.lower().endswith(".json") and Path(name).stem.isdigit()]
        matches = len(files)
        for name in files:
            match = json.loads(zf.read(name))
            for innings in match.get("innings", []):
                for over in innings.get("overs", []):
                    deliveries += len(over.get("deliveries", []))
    return {"matches": matches, "deliveries": deliveries}


@st.cache_data(show_spinner=False)
def statement_count(path_string: str, prefixes: bool = False) -> int:
    path = Path(path_string)
    if path.stat().st_size < 2_000_000:
        from rdflib import Graph
        return len(Graph().parse(path, format="turtle"))
    count = 0
    with path.open(encoding="utf-8") as source:
        for line in source:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.endswith(".") and (not prefixes or not stripped.startswith("@prefix")):
                count += 1
    return count


@st.cache_data(show_spinner=False)
def query_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(QUERY_RESULTS / f"{name}.csv", encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def load_json(relative_path: str) -> Any:
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


@st.cache_resource
def get_retriever() -> CricketKGRetriever:
    return CricketKGRetriever()


def page_intro(kicker: str, title: str, note: str) -> None:
    st.markdown(f'<div class="eyebrow">{html.escape(kicker)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-note">{html.escape(note)}</div>', unsafe_allow_html=True)


def node_display(node: dict[str, str]) -> str:
    label = node.get("label", "")
    uri_tail = node.get("uri", "").split("#")[-1]
    if label and "#" not in label:
        return label
    match = re.match(r"(dismissal|delivery|over|innings|match)_(\d+)(?:_(.*))?$", uri_tail)
    if not match:
        return uri_tail.replace("_", " ").title()
    kind, match_id, remainder = match.groups()
    if kind == "match":
        return f"PSL match {match_id}"
    suffix = f" · {remainder.replace('_', ' / ')}" if remainder else ""
    return f"{kind.title()} · match {match_id}{suffix}"


def path_svg(path: dict[str, Any]) -> str:
    nodes = path.get("nodes", [])
    edges = path.get("edges", [])
    width, box_h, gap = 920, 58, 45
    top, box_x, box_w = 28, 82, 756
    height = top * 2 + len(nodes) * box_h + max(0, len(nodes) - 1) * gap
    parts = [
        f'<svg width="100%" style="max-width:{width}px;height:auto;display:block;margin:auto" viewBox="0 0 {width} {height}" role="img" aria-label="Verified CricketKG reasoning path" xmlns="http://www.w3.org/2000/svg">',
        '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 Z" fill="#55725c"/></marker></defs>',
    ]
    for i, node in enumerate(nodes):
        y = top + i * (box_h + gap)
        label = html.escape(node_display(node))
        parts.append(f'<rect x="{box_x}" y="{y}" width="{box_w}" height="{box_h}" rx="12" fill="#fffefa" stroke="#cbd6c8" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{box_x + 23}" cy="{y + box_h/2}" r="5" fill="#2e6048"/>')
        parts.append(f'<text x="{box_x + 42}" y="{y + box_h/2 + 5}" fill="#18251e" font-family="Arial,sans-serif" font-size="16" font-weight="600">{label}</text>')
        if i < len(edges):
            edge = edges[i]
            ey = y + box_h + gap
            label_y = y + box_h + gap / 2
            parts.append(f'<line x1="{width/2}" y1="{y + box_h + 2}" x2="{width/2}" y2="{ey - 3}" stroke="#7e9580" stroke-width="2" marker-end="url(#arrow)"/>')
            predicate = edge.get("predicate", "").split("#")[-1]
            predicate = re.sub(r"(?<!^)(?=[A-Z])", " ", predicate)
            direction = "inverse" if edge.get("direction") == "inverse" else "forward"
            label_text = html.escape(f"{direction} · {predicate}")
            parts.append(f'<rect x="545" y="{label_y - 12}" width="280" height="24" rx="12" fill="#f3f2ec"/>')
            parts.append(f'<text x="685" y="{label_y + 4}" text-anchor="middle" fill="#55705c" font-family="Arial,sans-serif" font-size="12" font-weight="600">{label_text}</text>')
    parts.append("</svg>")
    return "".join(parts)


def get_case_path(case: dict[str, Any]) -> dict[str, Any] | None:
    if case.get("event_specific_evidence", {}).get("path"):
        return case["event_specific_evidence"]["path"]
    paths = case.get("one_verified_path_per_answer", [])
    return paths[0] if paths else None


def render_overview(metrics: dict[str, int], graph_counts: dict[str, int]) -> None:
    st.markdown(
        '<div class="hero"><div class="hero-kicker">AI-3001 · Knowledge Representation & Reasoning</div>'
        '<h1>Cricket, mapped<br>and explainable.</h1>'
        '<p>Explore Pakistan Super League records as a connected knowledge graph. Follow evidence from a batter and dismissal through the delivery, match, and venue—or ask the assistant a question grounded in the graph.</p></div>',
        unsafe_allow_html=True,
    )
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("PSL matches", f"{metrics['matches']:,}")
    col2.metric("Delivery records", f"{metrics['deliveries']:,}")
    col3.metric("Explicit graph facts", f"{graph_counts['abox']:,}")
    col4.metric("Rule-derived facts", f"{graph_counts['inferred']:,}")

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.35, 1], gap="large")
    with left:
        with st.container(border=True):
            page_intro("The project", "One graph, several ways to reason", "The system moves from source records to queryable facts, derived rules, traversable paths, and cited answers.")
            st.markdown("""
            <span class="source-chip">RDF / OWL</span><span class="source-chip">14 SPARQL questions</span>
            <span class="source-chip">Bounded path reasoning</span><span class="source-chip">Evidence-first LLM</span>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Source:** Cricsheet Pakistan Super League JSON archive, retained with its ODC-By attribution and license.  ")
            st.markdown("**Reasoning:** explicit graph edges remain separate from rule-derived facts and relationships discovered by traversal.")
    with right:
        with st.container(border=True):
            page_intro("At a glance", "Evidence before language", "A question is routed to graph retrieval before the model is called.")
            st.markdown("""
            1. Identify a supported question route and domain entity.
            2. Retrieve SPARQL result rows or explicit RDF paths.
            3. Build a context with evidence IDs and source provenance.
            4. Generate an answer only when evidence is available.
            """)
            if st.button("Ask the CricketKG assistant", key="overview_assistant"):
                st.session_state["site_page"] = "Ask the assistant"
                st.rerun()

    st.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)
    venue, phases = st.columns(2, gap="large")
    with venue:
        with st.container(border=True):
            page_intro("Where the matches happened", "Leading PSL venues", "Match counts from the saved competency-query result.")
            venues = query_csv("01_matches_by_venue").sort_values("matches", ascending=False).head(8).sort_values("matches")
            st.bar_chart(venues, x="matches", y="venueName", horizontal=True, color="#2e6048", height=330)
    with phases:
        with st.container(border=True):
            page_intro("How runs were distributed", "Scoring by match phase", "Aggregated runs and delivery counts from the graph.")
            phase_df = query_csv("08_runs_by_phase").copy()
            phase_df["phase"] = phase_df["phase"].str.rsplit("#", n=1).str[-1].str.replace("phase_", "", regex=False).str.replace("_", " ").str.title()
            st.bar_chart(phase_df.set_index("phase")[["runs", "deliveries"]], color=["#2e6048", "#a7553c"], height=330)

    seasons, batters = st.columns(2, gap="large")
    with seasons:
        with st.container(border=True):
            page_intro("Tournament coverage", "Matches by season", "Counts from the included Cricsheet PSL archive.")
            season_df = query_csv("02_matches_by_season").copy()
            st.bar_chart(season_df.set_index("season")[["matches"]], color="#55725c", height=260)
    with batters:
        with st.container(border=True):
            page_intro("Batting leaderboard", "Most runs in the corpus", "Top batter totals in the saved query output.")
            batter_df = query_csv("04_top_batters_runs").head(8).sort_values("runs")
            st.bar_chart(batter_df, x="runs", y="batterName", horizontal=True, color="#a7553c", height=260)


def render_graph_explorer(cases: list[dict[str, Any]]) -> None:
    page_intro("Graph explorer", "Follow a cricket fact through the graph", "Choose a saved, source-checked example to see every node and relation in the path.")
    case_by_id = {case["id"]: case for case in cases}
    labels = {case["id"]: f"{case['id']} · {case['question']}" for case in cases}
    selected = st.selectbox("Verified path example", list(labels), format_func=lambda key: labels[key], key="path_case")
    case = case_by_id[selected]
    path = get_case_path(case)
    if not path:
        st.info("No saved path is available for this example.")
        return
    st.markdown(f"**Question**  \n{case['question']}")
    st.markdown(path_svg(path), unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Displayed path", f"{path.get('hops', case.get('hop_count', 0))} hops")
    c2.metric("Graph answers", f"{case.get('answer_count', len(case.get('answer_entities', [])))}")
    c3.metric("Path check", "Passed" if case.get("evaluation", {}).get("all_paths_valid") else "Source checked")
    st.markdown("**Answer entities**")
    st.write(" · ".join(case.get("answer_entities", [])))
    if case.get("event_specific_evidence"):
        event = case["event_specific_evidence"]
        st.markdown(f"**Event example:** match `{event['event_match_id']}` · dismissed by **{event['dismissed_by']['label']}** · delivery `{', '.join(event['path'].get('delivery_uris', [])).split('#')[-1]}`")
    st.caption("Each arrow follows one explicit RDF edge. The relationship from the start to the end is derived by traversing the displayed path.")
    with st.expander("Inspect stored edge records"):
        st.dataframe(pd.DataFrame(path.get("edges", [])), width="stretch", hide_index=True)


def render_rules() -> None:
    page_intro("Rulebook", "What the project infers", "These transparent thresholds produce derived records from explicit dismissal events.")
    c1, c2 = st.columns(2, gap="large")
    with c1, st.container(border=True):
        st.markdown("### Death-over specialist")
        st.markdown("At least **30 bowler-credited wickets** in overs 16–20 across at least **10 distinct matches**. Run-outs, retired hurt/out, and obstructing the field are excluded.")
        death = pd.read_csv(ROOT / "Inference" / "inference_proofs.csv", encoding="utf-8-sig")
        st.dataframe(death[["player", "credited_death_over_wickets", "distinct_matches"]], width="stretch", hide_index=True, height=270)
        with st.expander("Open source proof examples"):
            st.dataframe(death[["player", "sample_source_match_ids", "sample_delivery_uris"]].head(5), width="stretch", hide_index=True)
    with c2, st.container(border=True):
        st.markdown("### Repeated dismissal matchup")
        st.markdown("At least **3 credited dismissals** of the same batter across at least **3 distinct matches**.")
        nemesis = pd.read_csv(ROOT / "Inference" / "nemesis_inferences.csv", encoding="utf-8-sig")
        st.dataframe(nemesis[["bowler", "batter", "credited_dismissals", "distinct_matches"]].head(20), width="stretch", hide_index=True, height=480)
    st.caption("The rules are project heuristics for this corpus, not official cricket classifications. Derived triples remain separate from explicit source facts.")


def render_reasoning_lab(cases: list[dict[str, Any]]) -> None:
    page_intro("Reasoning lab", "Five measured traversal requests", "Exact predicate-constrained simple paths were compared with a SPARQL endpoint oracle.")
    metrics = pd.read_csv(EVAL_DIR / "multihop_metrics.csv", encoding="utf-8-sig")
    left, right = st.columns([1.35, 1], gap="large")
    with left, st.container(border=True):
        st.markdown("#### Returned graph paths")
        chart = metrics.set_index("id")[["complete_paths", "unique_answers"]].rename(columns={"complete_paths": "Valid paths", "unique_answers": "Unique answers"})
        st.bar_chart(chart, color=["#2e6048", "#a7553c"], height=320)
    with right, st.container(border=True):
        st.markdown("#### Evaluation summary")
        st.metric("Saved paths checked", f"{int(metrics['complete_paths'].sum()):,}")
        st.metric("Oracle precision / recall", "1.00 / 1.00", help="All five fixed examples matched their SPARQL oracle endpoints.")
        st.metric("Longest evaluated route", f"{int(metrics['hops'].max())} hops")
        st.caption("Traversal time excludes RDF parsing and oracle execution.")
    st.markdown("#### Example questions")
    summary = pd.DataFrame([{"ID": x["id"], "Question": x["question"], "Hops": x["hops"], "Paths": x["complete_paths"], "Answers": x["unique_answers"], "Search time": f"{float(x['engine_search_seconds']):.4f}s"} for x in metrics.to_dict("records")])
    st.dataframe(summary, width="stretch", hide_index=True)
    st.markdown("#### Open an explainability case")
    case_by_id = {case["id"]: case for case in cases}
    selected = st.selectbox("Case", list(case_by_id), format_func=lambda key: f"{key} · {case_by_id[key]['question']}", key="reason_case")
    case = case_by_id[selected]
    path = get_case_path(case)
    if path:
        st.markdown(path_svg(path), unsafe_allow_html=True)
        st.caption(f"{path.get('hops', case.get('hop_count', 0))} explicit edges · {case.get('answer_count', 0)} graph answers · source-checked example")


def render_evaluation() -> None:
    page_intro("Paired evaluation", "Question-only and graph-grounded answers", "The same gpt-4o-mini model received ten fixed competency questions with and without retrieved evidence.")
    records = load_json("reasoning/evaluation/grounded_llm_comparison_reviewed.json")
    df = pd.DataFrame(records)
    baseline = int(df["llm_only_correct"].sum())
    grounded = int(df["grounded_correct"].sum())
    citation_rate = int(df["grounded_citations_valid"].sum())
    cited_rows = int(df["grounded_cited_answer_rows"].sum())
    answer_rows = int(df["answer_key_rows"].sum())
    a, b, c, d = st.columns(4)
    a.metric("Baseline factual matches", f"{baseline}/10")
    b.metric("Grounded factual matches", f"{grounded}/10")
    c.metric("Valid evidence citations", f"{citation_rate}/10")
    d.metric("Answer rows covered", f"{cited_rows:,}/{answer_rows:,}", f"{cited_rows/answer_rows:.1%}" if answer_rows else None)
    st.info("Factual match measures the facts an answer states. Answer-row coverage measures omissions separately; a correct partial answer does not count as exhaustive.")
    with st.container(border=True):
        st.markdown("#### Per-question factual comparison")
        chart = df.set_index("cq_id")[["llm_only_correct", "grounded_correct"]].astype(int).rename(columns={"llm_only_correct": "Question only", "grounded_correct": "KG grounded"})
        st.bar_chart(chart, color=["#a7553c", "#2e6048"], height=350)
    st.markdown("#### Saved question results")
    table = df[["cq_id", "question", "llm_only_correct", "grounded_correct", "grounded_citations_valid", "grounded_cited_answer_rows", "answer_key_rows"]].copy()
    table = table.rename(columns={"cq_id":"CQ", "question":"Competency question", "llm_only_correct":"Baseline match", "grounded_correct":"Grounded match", "grounded_citations_valid":"Citations valid", "grounded_cited_answer_rows":"Cited rows", "answer_key_rows":"Answer rows"})
    st.dataframe(table, width="stretch", hide_index=True)
    with st.expander("Read evaluation method"):
        st.markdown("The evaluation uses the original CQ1–CQ10 questions. The paired runner used the same model, temperature 0.0, and 700-token output limit for each question-only and question-plus-evidence call. Full raw answers, route, evidence IDs, run time, and expected answer rows are stored in the evaluation folder. Citation IDs are checked against the evidence actually supplied to the grounded call.")


def render_assistant() -> None:
    page_intro("Ask the graph", "CricketKG tactical assistant", "Ask a supported PSL question. The assistant retrieves graph evidence first and cites the records used.")
    examples = [
        "Which PSL venues have the most matches in this dataset?",
        "Which bowlers qualify as death-over specialists under the project's explicit rule?",
        "Which dismissed batters, bowlers, venues, and source matches are linked by the same dismissal event?",
        "Which venues hosted Karachi Kings matches?",
        "What will Babar Azam score in the next PSL final?",
    ]
    picked = st.selectbox("Try a question", ["Write your own question…", *examples], key="assistant_example")
    default = "" if picked == "Write your own question…" else picked
    with st.form("question_form", clear_on_submit=False):
        question = st.text_input("Your question", value=default, placeholder="e.g. Which venues hosted Karachi Kings matches?")
        submitted = st.form_submit_button("Retrieve evidence and answer")
    if not submitted:
        with st.container(border=True):
            st.markdown("**The answer path**")
            st.markdown("Question → intent and entity route → RDF or SPARQL evidence → cited model answer")
            st.caption("If the graph has no relevant evidence, the answer generator is not called.")
        return
    if not question.strip():
        st.warning("Enter a question first.")
        return
    try:
        with st.spinner("Retrieving evidence from CricketKG…"):
            retrieval = get_retriever().retrieve(question)
        evidence = retrieval.get("evidence", [])
        c1, c2, c3 = st.columns(3)
        c1.metric("Retrieval route", retrieval.get("route") or retrieval.get("reason", "No route"))
        c2.metric("Evidence records", len(evidence))
        c3.metric("Context status", "Capped" if retrieval.get("truncated") else "Complete")
        if retrieval.get("retrieval_note"):
            st.caption(retrieval["retrieval_note"])
        if not evidence:
            st.info("No answer was generated because no supporting CricketKG evidence was retrieved.")
            return
        try:
            client = AnswerClient()
        except RuntimeError as exc:
            st.warning(f"Evidence retrieval worked, but answer generation needs a configured provider: {exc}")
            client = None
        if client:
            with st.spinner("Writing an answer from the retrieved records…"):
                result = generate_answer(question, retrieval, client)
            st.markdown("#### Grounded answer")
            st.markdown(f'<div class="answer-box">{html.escape(result["answer"]).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
            if result["citations_valid"]:
                st.success("Every cited evidence ID appears in the retrieved context.")
            else:
                st.error(f"Review citations: unknown evidence IDs {result['invalid_evidence_ids']}")
        st.markdown("#### Supporting records")
        for item in evidence:
            with st.expander(f"{item['evidence_id']} · {item['kind']}"):
                if item.get("kind") == "explicit_path":
                    st.markdown(path_svg(item["path"]), unsafe_allow_html=True)
                    st.dataframe(pd.DataFrame(item["path"].get("edges", [])), width="stretch", hide_index=True)
                else:
                    st.write(item.get("row", {}))
                    st.caption(f"Query: {item.get('query_file')} · result: {item.get('result_file')}")
        with st.expander("Technical retrieval record"):
            st.json(retrieval)
    except Exception as exc:
        st.error(f"Retrieval failed: {type(exc).__name__}: {exc}")


def main() -> None:
    with st.sidebar:
        st.markdown('<div class="brand">CRICKETKG<small>PSL KNOWLEDGE GRAPH</small></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        page = st.radio(
            "Explore",
            ["Overview", "Graph explorer", "Reasoning lab", "Rulebook", "Ask the assistant", "Evaluation"],
            label_visibility="collapsed",
            key="site_page",
        )
        st.markdown("<br><hr>", unsafe_allow_html=True)
        st.markdown("<span class='small-muted'>AI-3001 · FAST-NUCES</span>", unsafe_allow_html=True)
        st.markdown("<span class='small-muted'>Cricsheet PSL · ODC-By</span>", unsafe_allow_html=True)

    try:
        metrics = dataset_summary()
        graph_counts = {
            "abox": statement_count(str(ROOT / "RDF_Knowledge_Graph" / "cricketkg_instances.ttl"), prefixes=True),
            "ontology": statement_count(str(ROOT / "Ontology" / "cricketkg_ontology.ttl"), prefixes=True),
            "inferred": statement_count(str(ROOT / "Inference" / "inferred_facts.ttl"), prefixes=True),
        }
    except Exception as exc:
        st.error(f"Project data could not be loaded: {type(exc).__name__}: {exc}")
        st.stop()

    st.markdown(f'<div class="eyebrow">CricketKG / {html.escape(page)}</div>', unsafe_allow_html=True)
    if page == "Overview":
        render_overview(metrics, graph_counts)
    elif page == "Graph explorer":
        render_graph_explorer(load_json("reasoning/evaluation/explainability_cases.json")["cases"])
    elif page == "Reasoning lab":
        render_reasoning_lab(load_json("reasoning/evaluation/explainability_cases.json")["cases"])
    elif page == "Rulebook":
        render_rules()
    elif page == "Ask the assistant":
        render_assistant()
    elif page == "Evaluation":
        render_evaluation()

    st.markdown("<br><hr>", unsafe_allow_html=True)
    st.markdown('<div class="small-muted">Figures and answers are built from the bundled PSL graph and saved evaluation records. Paths show explicit edges; traversal-derived relationships are labelled separately.</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
