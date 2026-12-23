"""API, clustering, and dashboard transport regression checks."""

import pandas as pd
import pytest
import requests
from fastapi.testclient import TestClient

from src.analytics.clustering import run_clustering
from src.api.main import app
from src.dashboard.utils.api import screen_results
from src.screener.engine import ROOT, latest, presets, screen


@pytest.fixture(scope="module")
def client():
    """Run the app with its normal startup lifecycle."""
    with TestClient(app) as live:
        yield live


def test_health(client):
    """Verify the core database inventory and uptime."""
    payload = client.get("/api/v1/health").json()
    assert payload["status"] == "ok"
    assert len(payload["db_row_counts"]) == 10
    assert payload["db_row_counts"]["companies"] == 92
    assert payload["uptime_seconds"] >= 0


def test_companies(client):
    """Verify master list counts and ticker, search, and sector filtering."""
    assert len(client.get("/api/v1/companies").json()) == 92
    assert client.get("/api/v1/companies/tcs").json()["id"] == "TCS"
    assert client.get("/api/v1/companies/INVALID").status_code == 404
    assert [
        row["id"]
        for row in client.get("/api/v1/companies", params={"search": "TCS"}).json()
    ] == ["TCS"]
    assert {
        row["broad_sector"]
        for row in client.get("/api/v1/companies", params={"sector": "IT"}).json()
    } == {"Information Technology"}


@pytest.mark.parametrize("statement", ["pl", "bs", "cashflow"])
def test_statements(client, statement):
    """Check inclusive period limits and invalid ranges."""
    url = f"/api/v1/companies/TCS/{statement}"
    assert len(client.get(url).json()) >= 10
    result = client.get(
        url, params={"from_year": "2023-03", "to_year": "2024-03"}
    ).json()
    assert [row["year"] for row in result] == ["2023-03", "2024-03"]
    assert (
        client.get(
            url, params={"from_year": "2024-03", "to_year": "2023-03"}
        ).status_code
        == 400
    )


def test_ratios(client):
    """Check historical breadth and exact-year selection."""
    url = "/api/v1/companies/TCS/ratios"
    assert len({row["year"][:4] for row in client.get(url).json()}) >= 10
    (row,) = client.get(url, params={"year": "2024-03"}).json()
    assert row["year"] == "2024-03" and row["return_on_equity_pct"] > 0


def test_download(client):
    """Check real PDF bytes and the logged missing-company case."""
    found = client.get("/api/v1/companies/TCS/tearsheet")
    assert found.headers[
        "content-type"
    ] == "application/pdf" and found.content.startswith(b"%PDF")
    assert client.get("/api/v1/companies/JIOFIN/tearsheet").status_code == 404


def test_sectors(client):
    """Check all supplied sectors and the IT alias without adding synthetic groups."""
    data = client.get("/api/v1/sectors").json()
    assert len(data) == 10 and sum(row["company_count"] for row in data) == 92
    assert {
        row["broad_sector"] for row in client.get("/api/v1/sectors/IT/companies").json()
    } == {"Information Technology"}
    assert client.get("/api/v1/sectors/UNKNOWN/companies").status_code == 404


def test_peers_and_comparison(client):
    """Verify group percentiles, the radar payload, and non-member handling."""
    data = client.get("/api/v1/peers/IT%20Services").json()
    assert (
        max(data, key=lambda row: row["return_on_equity_pct_rank"])["company_id"]
        == "TCS"
    )
    group = client.get("/api/v1/companies/TCS/peers/compare").json()["groups"][0]
    assert len(group["axes"]) == len(group["peer_average"]) == 8
    assert group["benchmark"]
    assert client.get("/api/v1/peers/UNKNOWN").status_code == 404
    assert not client.get("/api/v1/companies/JIOFIN/peers/compare").json()["groups"]


def test_market_portfolio_and_documents(client):
    """Verify valuation periods, portfolio summary rows, and link flags."""
    market = client.get("/api/v1/market-cap/TCS").json()
    assert [row["year"] for row in market] == list(range(2019, 2025))
    assert all(row["simulated"] for row in market)
    assert len(client.get("/api/v1/portfolio/stats").json()) == 10
    assert all(
        isinstance(row["is_url_valid"], bool)
        for row in client.get("/api/v1/companies/TCS/documents").json()
    )


def test_screener_validation_and_order(client):
    """Compare custom and preset results to the shared rule engine."""
    endpoint = "/api/v1/screener"
    result = client.get(endpoint, params={"min_roe": 15, "max_de": 1}).json()
    assert all(
        row["return_on_equity_pct"] >= 15 and row["debt_to_equity"] <= 1
        for row in result
    )
    scores = [row["composite_quality_score"] for row in result]
    assert scores == sorted(scores, reverse=True)
    for name in presets():
        payload = client.get(endpoint, params={"preset": name}).json()
        assert [row["company_id"] for row in payload] == screen(
            latest(), name
        ).company_id.tolist()
    for bad in ("oops", "inf", "NaN"):
        assert client.get(endpoint, params={"min_roe": bad}).status_code == 400
    assert client.get(endpoint, params={"rules": "[1]"}).status_code == 400


def test_dashboard_transport(client, monkeypatch):
    """Check that dashboard filters reach the actual FastAPI route via its adapter."""
    monkeypatch.setenv("NIFTY100_API_URL", "http://testserver")
    monkeypatch.setattr(
        requests, "get", lambda url, params, timeout: client.get(url, params=params)
    )
    snapshot = latest()
    rules = presets()["Quality Compounder"]
    actual, label = screen_results(snapshot, rules)
    assert label == "FastAPI"
    assert actual.company_id.tolist() == screen(snapshot, rules).company_id.tolist()


def test_contract_and_clusters(client):
    """Check 16 routes and deterministic assignments for all 92 companies."""
    assert len(client.get("/openapi.json").json()["paths"]) == 16
    labels, profiles, inertia = run_clustering(latest())
    expected = pd.read_csv(ROOT / "output/cluster_labels.csv")
    pd.testing.assert_frame_equal(labels, expected, check_dtype=False)
    assert len(labels) == 92 and set(labels.cluster_id) == set(range(5))
    assert len(profiles) == 5 and list(inertia.index) == list(range(2, 11))
