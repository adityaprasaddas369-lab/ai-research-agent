from types import SimpleNamespace

from fastapi.testclient import TestClient

import api
from database import save_run, list_runs, get_run


client = TestClient(api.app)


def sample_result():

    return {
        "question": "AI research testing",
        "report_status": "Unverified cited draft",
        "findings": [],
        "evidence": [
            {
                "source_id": "S1",
                "title": "Test publication",
                "url": "https://example.com",
                "abstract": "Test abstract"
            }
        ]
    }


def test_save_and_retrieve(tmp_path):

    db = tmp_path / "test.db"

    run_id = save_run(
        sample_result(), 12.5, db
    )

    result = get_run(run_id, db)

    assert result["question"] == "AI research testing"
    assert result["response_time"] == 12.5


def test_history_order(tmp_path):

    db = tmp_path / "test.db"

    first = save_run(sample_result(), 10, db)
    second = save_run(sample_result(), 20, db)

    runs = list_runs(db_path=db)

    assert runs[0]["id"] == second
    assert runs[1]["id"] == first


def test_missing_record(tmp_path):

    db = tmp_path / "test.db"

    assert get_run(999, db) is None


def test_abstract_not_saved(tmp_path):

    db = tmp_path / "test.db"

    run_id = save_run(sample_result(), 10, db)

    result = get_run(run_id, db)

    assert "abstract" not in result["report"]["sources"][0]


def test_api_history(tmp_path, monkeypatch):

    db = tmp_path / "test.db"

    monkeypatch.setenv("AI_RESEARCH_DB_PATH", str(db))

    run_id = save_run(sample_result(), 10, db)

    response = client.get("/history")

    assert response.status_code == 200
    assert len(response.json()) == 1

    detail = client.get(f"/history/{run_id}")

    assert detail.status_code == 200

    missing = client.get("/history/999")

    assert missing.status_code == 404


def test_optional_history(tmp_path, monkeypatch):

    db = tmp_path / "test.db"

    monkeypatch.setenv("AI_RESEARCH_DB_PATH", str(db))

    fake_agent = SimpleNamespace(
        invoke=lambda state: sample_result()
    )

    monkeypatch.setattr(api, "agent", fake_agent)

    response = client.post(
        "/research",
        json={
            "question": "AI research testing",
            "save_history": False
        }
    )

    assert response.status_code == 200
    assert response.json()["history_id"] is None
    assert list_runs(db_path=db) == []

    response = client.post(
        "/research",
        json={
            "question": "AI research testing",
            "save_history": True
        }
    )

    assert response.status_code == 200
    assert response.json()["history_id"] is not None
    assert len(list_runs(db_path=db)) == 1