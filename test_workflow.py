import json
import pytest

from types import SimpleNamespace

import agent

from reporting import validate_report
from research_tools import normalize_title


def test_valid_citations():

    raw = json.dumps({
        "findings": [
            {
                "text": "Example finding.",
                "source_ids": ["S1"]
            }
        ]
    })

    assert len(validate_report(raw, {"S1"})) == 1


def test_invented_citation_rejected():

    raw = json.dumps({
        "findings": [
            {
                "text": "Example finding.",
                "source_ids": ["S99"]
            }
        ]
    })

    with pytest.raises(ValueError):
        validate_report(raw, {"S1"})


def test_missing_citation_rejected():

    raw = json.dumps({
        "findings": [
            {
                "text": "Example finding.",
                "source_ids": []
            }
        ]
    })

    with pytest.raises(ValueError):
        validate_report(raw, {"S1"})


def test_invalid_json_rejected():

    with pytest.raises(ValueError):
        validate_report("Invalid response", {"S1"})


def test_duplicate_title_normalization():

    assert normalize_title(
        "Machine Learning: Security"
    ) == normalize_title(
        "machine learning security"
    )


# Simulated papers for offline testing
def sample_papers():

    return [
        {
            "title": title,
            "abstract": "Synthetic evidence for control flow testing. " * 10,
            "doi": f"10.0000/test{index}",
            "url": f"https://example.com/{index}"
        }

        for index, title in enumerate([
            "Machine learning network intrusion detection",
            "Machine learning for network intrusion detection"
        ], 1)
    ]


def fake_model(source_id):

    def invoke(prompt):

        if "academic research planner" in prompt:

            return SimpleNamespace(
                content="SEARCH_QUERY: machine learning network intrusion detection"
            )

        return SimpleNamespace(
            content=json.dumps({
                "findings": [
                    {
                        "text": "Simulated finding.",
                        "source_ids": [source_id]
                    }
                ]
            })
        )

    return SimpleNamespace(invoke=invoke)


def test_complete_workflow(monkeypatch):

    monkeypatch.setattr(
        agent, "model", fake_model("S1")
    )

    monkeypatch.setattr(
        agent,
        "search_papers",
        lambda *args, **kwargs: sample_papers()
    )

    result = agent.agent.invoke({
        "question": "Machine learning network intrusion detection"
    })

    assert result["report_status"] == "Unverified cited draft"
    assert len(result["findings"]) == 1


def test_insufficient_evidence(monkeypatch):

    monkeypatch.setattr(
        agent, "model", fake_model("S1")
    )

    monkeypatch.setattr(
        agent,
        "search_papers",
        lambda *args, **kwargs: []
    )

    result = agent.agent.invoke({
        "question": "Machine learning network intrusion detection"
    })

    assert result["report_status"] == "Insufficient eligible evidence"
    assert result["findings"] == []


def test_workflow_rejects_fake_source(monkeypatch):

    monkeypatch.setattr(
        agent, "model", fake_model("S99")
    )

    monkeypatch.setattr(
        agent,
        "search_papers",
        lambda *args, **kwargs: sample_papers()
    )

    result = agent.agent.invoke({
        "question": "Machine learning network intrusion detection"
    })

    assert result["report_status"].startswith("Draft withheld")
    assert result["findings"] == []

def test_placeholder_finding_rejected():

    raw = json.dumps({
        "findings": [
            {
                "text": "A finding supported by the abstracts",
                "source_ids": ["S1"]
            }
        ]
    })

    with pytest.raises(ValueError):
        validate_report(raw, {"S1"})