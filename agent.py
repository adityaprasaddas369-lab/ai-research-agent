import os
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
from requests import RequestException

from research_tools import search_papers
from evidence import rank_papers, extract_keywords
from reporting import generate_report


model = ChatOllama(
    model="qwen2.5:1.5b-instruct",
    base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
    temperature=0
)


class ResearchState(TypedDict):
    question: str
    plan: str
    search_query: str
    query_source: str
    papers: list
    search_error: str
    evidence: list
    findings: list
    report_status: str


def keywords(text):
    return extract_keywords(text) - {
        "search", "query", "academic", "short"
    }


def validate_query(candidate, question):

    if not candidate or len(candidate) > 200:
        return False

    original_words = keywords(question)
    candidate_words = keywords(candidate)

    overlap = original_words & candidate_words

    return bool(original_words) and (
        len(overlap) >= min(2, len(original_words))
    )


# Node 1: Research planner
def planner(state: ResearchState):

    prompt = f"""
You are an academic research planner.

Question: {state['question']}

Put actual relevant search keywords on the first
line after SEARCH_QUERY:

Then write:
1. Research objective
2. Three research questions
3. Suggested research approach

Do not invent research findings.
"""

    response = model.invoke(prompt)
    plan = str(response.content)

    query = state["question"]
    query_source = "Original question fallback"

    for line in plan.splitlines():

        if line.startswith("SEARCH_QUERY:"):

            candidate = line.split(":", 1)[1].strip()

            if validate_query(candidate, state["question"]):
                query = candidate
                query_source = "AI-generated search query"

            break

    return {
        "plan": plan,
        "search_query": query,
        "query_source": query_source
    }


# Node 2: Research tool
def researcher(state: ResearchState):

    print("\nSearching academic publications...")

    try:

        papers = search_papers(
            state["search_query"],
            limit=5,
            require_abstract=True
        )

        return {
            "papers": papers,
            "search_error": ""
        }

    except RequestException as error:

        return {
            "papers": [],
            "search_error": str(error)
        }


# Node 3: Evidence assessment
def assessor(state: ResearchState):

    print("Assessing academic sources...")

    ranked = rank_papers(
        state["question"],
        state["papers"]
    )

    eligible = [
        paper for paper in ranked

        if paper["eligible"]
        and len(paper.get("abstract", "").split()) >= 40
    ]

    evidence = []

    for index, paper in enumerate(eligible[:3], 1):

        evidence.append({
            **paper,
            "source_id": f"S{index}"
        })

    return {"evidence": evidence}


# Conditional routing
def next_step(state: ResearchState):

    if len(state["evidence"]) >= 2:
        return "report"

    return "insufficient"


# Node 4: Report generation
def reporter(state: ResearchState):

    print("Generating research draft...")

    try:

        findings = generate_report(
            model,
            state["question"],
            state["evidence"]
        )

        return {
            "findings": findings,
            "report_status": "Unverified cited draft"
        }

    except Exception as error:

        return {
            "findings": [],
            "report_status": f"Draft withheld: {error}"
        }


# Alternative node
def insufficient(state: ResearchState):

    return {
        "findings": [],
        "report_status": "Insufficient eligible evidence"
    }


# Build LangGraph workflow
workflow = StateGraph(ResearchState)

workflow.add_node("planner", planner)
workflow.add_node("researcher", researcher)
workflow.add_node("assessor", assessor)
workflow.add_node("report", reporter)
workflow.add_node("insufficient", insufficient)

workflow.add_edge(START, "planner")
workflow.add_edge("planner", "researcher")
workflow.add_edge("researcher", "assessor")

workflow.add_conditional_edges(
    "assessor",
    next_step,
    {
        "report": "report",
        "insufficient": "insufficient"
    }
)

workflow.add_edge("report", END)
workflow.add_edge("insufficient", END)

agent = workflow.compile()


if __name__ == "__main__":

    question = input(
        "Enter your research question: "
    ).strip()

    if not question:
        raise SystemExit("Please enter a research question.")

    result = agent.invoke({
        "question": question
    })

    print("\n--- RESEARCH PLAN ---\n")
    print(result["plan"])

    print("\n--- SEARCH QUERY ---\n")
    print(result["search_query"])
    print("Query source:", result["query_source"])

    if result["search_error"]:
        print("Search error:", result["search_error"])

    print("\n--- SHORTLISTED SOURCES ---\n")

    for paper in result["evidence"]:

        print(f"[{paper['source_id']}] {paper['title']}")
        print(f"Relevance: {paper['relevance_score']:.0%}")
        print(f"Link: {paper['url']}\n")

    print("\n--- RESEARCH REPORT ---\n")

    print("Status:", result["report_status"])

    for finding in result["findings"]:

        citations = " ".join(
            f"[{source_id}]"
            for source_id in finding["source_ids"]
        )

        print(f"- {finding['text']} {citations}")

    print("\nResults require human verification.")