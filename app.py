import time
import streamlit as st

import os
import requests

API_URL = os.getenv("AI_RESEARCH_API_URL", "http://127.0.0.1:8000").rstrip("/")


st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔬",
    layout="wide"
)


st.title("AI Research Agent")

st.caption(
    "Academic research assistant powered by LangGraph and Qwen2.5"
)


with st.sidebar:

    st.header("System configuration")

    st.write("**Model:** Qwen2.5 1.5B")

    st.write("**Runtime:** Local Ollama")

    st.write("**Orchestration:** LangGraph")

    st.write("**Data source:** Crossref")
    st.write("**Backend:** FastAPI")

    st.divider()

    st.subheader("Research workflow")

    st.write("1. Research planning")
    st.write("2. Search query validation")
    st.write("3. Academic retrieval")
    st.write("4. Evidence ranking")
    st.write("5. Conditional report generation")
    st.write("6. Citation validation")

    st.divider()

    st.caption("Developed by Aditya Prasad Das")


with st.form("research_form"):

    question = st.text_area(
        "Research question",
        placeholder="How does machine learning improve cybersecurity?",
        max_chars=1000
    )

    st.caption(
        "The search query is sent to Crossref. "
        "Language model generation runs locally."
    )

    save_history = st.checkbox("Save this research to local history")

    submitted = st.form_submit_button(
        "Start research",
        type="primary"
    )


if submitted:

    if not question.strip():

        st.warning("Please enter a research question.")

    else:

        st.session_state.pop("result", None)

        try:

            with st.spinner(
                "Planning research, collecting evidence and generating draft..."
            ):

                start = time.perf_counter()

                response = requests.post(
                    f"{API_URL}/research",
                    json={"question": question.strip(), "save_history": save_history},
                    timeout=(5, 300)
                )

                response.raise_for_status()
                payload = response.json()
                result = payload["result"]
                if payload.get("history_id"):
                    st.success("Research saved to local history.")
                if payload.get("history_error"):
                    st.warning(payload["history_error"])

                elapsed = time.perf_counter() - start

                st.session_state["result"] = result
                st.session_state["elapsed"] = elapsed

        except Exception as error:

            st.error("Research failed. Check FastAPI, Ollama and your internet connection.")
            st.text(str(error))


if "result" in st.session_state:

    result = st.session_state["result"]

    st.divider()

    st.subheader("Research results")
    st.text(result["question"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Sources retrieved",
        len(result["papers"])
    )

    col2.metric(
        "Shortlisted sources",
        len(result["evidence"])
    )

    col3.metric(
        "Draft findings",
        len(result["findings"])
    )

    col4.metric(
        "Response time",
        f"{st.session_state['elapsed']:.1f} s"
    )

    if result["search_error"]:
        st.warning("Academic search failed.")
        st.text(result["search_error"])

    report_tab, sources_tab, plan_tab = st.tabs([
        "Research report",
        "Academic sources",
        "Research plan"
    ])

    with report_tab:

        st.subheader("Research findings")

        st.text(result["report_status"])

        if result["findings"]:

            for finding in result["findings"]:

                with st.container(border=True):

                    citations = " ".join(
                        f"[{source_id}]"
                        for source_id in finding["source_ids"]
                    )

                    st.text(finding["text"])
                    st.caption(citations)

        else:

            st.info("No research draft was accepted.")

        st.warning(
            "Source-ID validation does not guarantee factual accuracy. "
            "All findings require human verification."
        )

    with sources_tab:

        st.subheader("Shortlisted academic publications")

        for paper in result["evidence"]:

            with st.container(border=True):

                st.text(f"[{paper['source_id']}] {paper['title']}")

                st.caption(
                    f"Published: {paper.get('year')} | "
                    f"Type: {paper.get('type', 'Unknown')}"
                )

                st.progress(paper["relevance_score"])

                st.caption(
                    f"Title keyword relevance: "
                    f"{paper['relevance_score']:.0%}"
                )

                st.link_button(
                    "View publication",
                    paper["url"]
                )

                with st.expander("View retrieved abstract"):
                    st.text(paper.get("abstract", "Unavailable"))


    with plan_tab:

        st.subheader("Research strategy")

        st.text(result["plan"])

        st.subheader("Search query")

        st.text(result["search_query"])

        st.caption(result["query_source"])

    report_lines = [
        "AI RESEARCH AGENT",
        "Developed by Aditya Prasad Das",
        "",
        "Question: " + result["question"],
        "Status: " + result["report_status"],
        "",
        "RESEARCH FINDINGS"
    ]

    for finding in result["findings"]:
        citations = " ".join(
            f"[{source_id}]"
            for source_id in finding["source_ids"]
        )
        report_lines.append(
            f"- {finding['text']} {citations}"
        )

    report_lines.append("\nACADEMIC SOURCES")

    for paper in result["evidence"]:
        report_lines.append(
            f"[{paper['source_id']}] {paper['title']}"
        )
        report_lines.append(paper["url"])

    report_lines.append(
        "\nAll findings require human verification."
    )

    st.download_button(
        label="Download research report",
        data="\n".join(report_lines),
        file_name="research-report.txt",
        mime="text/plain"
    )


st.divider()
st.subheader("Research history")

if st.button("Refresh research history"):

    try:
        response = requests.get(
            f"{API_URL}/history",
            timeout=10
        )
        response.raise_for_status()
        st.session_state["saved_runs"] = response.json()

    except requests.RequestException:
        st.error("Could not load research history.")

if "saved_runs" in st.session_state:

    saved_runs = st.session_state["saved_runs"]

    if not saved_runs:
        st.info("No saved research reports.")

    else:
        for run in saved_runs:

            with st.container(border=True):

                st.text(run["question"])
                st.caption(run["created_at"])
                st.text(run["status"])

                if st.button(
                    "Open saved report",
                    key=f"report_{run['id']}"
                ):

                    try:
                        response = requests.get(
                            f"{API_URL}/history/{run['id']}",
                            timeout=10
                        )
                        response.raise_for_status()
                        st.session_state["saved_report"] = response.json()

                    except requests.RequestException:
                        st.error("Could not open saved report.")

if "saved_report" in st.session_state:

    saved = st.session_state["saved_report"]

    st.subheader("Saved report")
    st.text(saved["question"])
    st.text(saved["status"])

    for finding in saved["report"]["findings"]:

        citations = " ".join(
            f"[{source_id}]"
            for source_id in finding["source_ids"]
        )

        st.text(f"{finding['text']} {citations}")

    st.subheader("Saved sources")

    for paper in saved["report"]["sources"]:

        st.text(f"[{paper['source_id']}] {paper['title']}")
        st.link_button("View publication", paper["url"])

    st.warning("All findings require human verification.")
