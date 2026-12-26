from __future__ import annotations

from fastapi.testclient import TestClient

from api.index import app


client = TestClient(app)


def test_health_and_static_home() -> None:
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    home = client.get("/")
    assert home.status_code == 200
    assert "SmartBiz AI Analytics" in home.text


def test_dashboard_response() -> None:
    response = client.get(
        "/api/dashboard",
        params={
            "start_date": "2011-01-01",
            "end_date": "2011-12-31",
            "countries": ["United Kingdom"],
            "clusters": 4,
            "forecast_months": 6,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["kpis"]["revenue"] > 0
    assert body["daily_sales"]
    assert body["country_sales"]
    assert body["top_products"]
    assert body["customer_segments"]
    assert body["forecast"]
    assert body["insights"]


def test_invalid_date_returns_bad_request() -> None:
    response = client.get(
        "/api/dashboard",
        params={"start_date": "not-a-date", "end_date": "2011-12-31"},
    )
    assert response.status_code == 400
