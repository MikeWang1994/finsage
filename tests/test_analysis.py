from fastapi.testclient import TestClient

from finsage.main import app


def test_health():
    c = TestClient(app)
    r = c.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_analyze_maotai():
    c = TestClient(app)
    r = c.post(
        "/api/v1/analyze",
        json={"query": "分析贵州茅台的毛利率和ROE", "symbol": "600519"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["symbol"] == "600519"
    assert any(m["name"] == "gross_margin" for m in body["metrics"])
    assert body["insights"]


def test_analyze_missing_symbol():
    c = TestClient(app)
    r = c.post("/api/v1/analyze", json={"query": "分析某只股票"})
    assert r.status_code == 400


def test_screen_low_valuation_high_roe():
    c = TestClient(app)
    r = c.post(
        "/api/v1/screen",
        json={"query": "筛选低估值高ROE的股票", "top_n": 5},
    )
    assert r.status_code == 200
    body = r.json()
    assert len(body["candidates"]) <= 5
    assert body["rationale"]


def test_report():
    c = TestClient(app)
    r = c.post("/api/v1/report", json={"symbol": "600519"})
    assert r.status_code == 200
    body = r.json()
    assert body["symbol"] == "600519"
    assert body["financials"]
