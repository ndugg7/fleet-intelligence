"""FastAPI endpoint integration tests."""
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_and_core_endpoints():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert r.json()["rag_chunks_loaded"] >= 700

    assert client.get("/api/overview").status_code == 200
    assert client.get("/api/partners").status_code == 200
    assert client.get("/api/partners/PRT-018").status_code == 200
    assert client.get("/api/partners/PRT-999").status_code == 404
    assert client.get("/api/technicians").status_code == 200
    assert client.get("/api/deployments/forecast?region=Texas").status_code == 200
    assert client.get("/api/deployments/upcoming?region=Texas").status_code == 200
    assert client.get("/api/commercial").status_code == 200
    assert client.get("/api/field-intel/summary").status_code == 200
    assert client.get("/api/field-intel/search?q=Texas+expansion").status_code == 200
    assert client.get("/api/knowledge").status_code == 200
    assert client.get("/api/agent/status").status_code == 200


def test_scenario_and_reports_endpoints():
    s = client.post("/api/deployments/scenario", json={"region": "Texas", "demand_growth_pct": 30})
    assert s.status_code == 200
    assert s.json()["simulated"]["monthly_demand"] > s.json()["baseline"]["monthly_demand"]

    b = client.get("/api/reports/executive-briefing")
    assert b.status_code == 200
    assert "Weekly Operational Briefing" in b.text

    p = client.get("/api/reports/partner-review/PRT-011")
    assert p.status_code == 200
    assert "PRT-011" in p.text

    n = client.get("/api/reports/negotiation-brief")
    assert n.status_code == 200
    assert "Negotiation Principles" in n.text


def test_readonly_sql_endpoint_rejects_write():
    res = client.post("/api/agent/sql", json={"sql": "DELETE FROM deployments"})
    assert res.status_code == 400


def test_knowledge_methodology_matches_embedder_dims():
    res = client.get("/api/knowledge")
    assert res.status_code == 200
    assert "96-dim TruncatedSVD" in res.json()["retrieval_methodology"]


def test_agent_status_never_exposes_api_key():
    res = client.get("/api/agent/status")
    assert res.status_code == 200
    body_text = res.text.lower()
    assert "gemini_api_key" not in body_text
    assert "aiza" not in body_text
    assert "daily_limit" in res.json()["mode"]


def test_agent_input_length_limit():
    too_long = "x" * 650
    res = client.post("/api/agent/query", json={"question": too_long})
    assert res.status_code == 422
