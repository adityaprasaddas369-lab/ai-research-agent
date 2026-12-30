from types import SimpleNamespace
from requests import Timeout
import agent


QUESTION = "How can AI improve cloud computing security?"


def test_relevant_query():
    assert agent.validate_query(
        "AI cloud security", QUESTION
    )


def test_placeholder_query():
    assert not agent.validate_query(
        "a short academic search query", QUESTION
    )


def test_unrelated_query():
    assert not agent.validate_query(
        "Cooking recipes", QUESTION
    )


def test_empty_query():
    assert not agent.validate_query(
        "", QUESTION
    )


def test_long_query():
    assert not agent.validate_query(
        "cloud security " * 30, QUESTION
    )


def test_planner_fallback(monkeypatch):

    fake_model = SimpleNamespace(
        invoke=lambda prompt: SimpleNamespace(
            content="SEARCH_QUERY: a short academic search query"
        )
    )

    monkeypatch.setattr(agent, "model", fake_model)

    result = agent.planner({
        "question": QUESTION
    })

    assert result["search_query"] == QUESTION


def test_api_failure(monkeypatch):

    def fake_search(*args, **kwargs):
        raise Timeout("Simulated API timeout")

    monkeypatch.setattr(
        agent, "search_papers", fake_search
    )

    result = agent.researcher({
        "search_query": QUESTION
    })

    assert result["papers"] == []
    assert result["search_error"]