from fastapi.testclient import TestClient
from types import SimpleNamespace

import api


client = TestClient(api.app)


def test_home():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "AI Research Agent"


def test_health():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_empty_question():

    response = client.post(
        "/research",
        json={"question": "   "}
    )

    assert response.status_code == 422


def test_long_question():

    response = client.post(
        "/research",
        json={"question": "a" * 1001}
    )

    assert response.status_code == 422


def test_successful_research(monkeypatch):

    fake_agent = SimpleNamespace(
        invoke=lambda state: {
            "question": state["question"],
            "report_status": "Unverified cited draft",
            "findings": []
        }
    )

    monkeypatch.setattr(api, "agent", fake_agent)

    response = client.post(
        "/research",
        json={"question": "Machine learning research"}
    )

    assert response.status_code == 200
    assert response.json()["result"]["question"] == "Machine learning research"


def test_busy_server():

    api.research_lock.acquire()

    try:

        response = client.post(
            "/research",
            json={"question": "AI research"}
        )

        assert response.status_code == 429

    finally:

        api.research_lock.release()


def test_backend_failure(monkeypatch):

    def fail(state):
        raise RuntimeError("Simulated model failure")

    monkeypatch.setattr(
        api,
        "agent",
        SimpleNamespace(invoke=fail)
    )

    response = client.post(
        "/research",
        json={"question": "AI research"}
    )

    assert response.status_code == 502
    assert not api.research_lock.locked()