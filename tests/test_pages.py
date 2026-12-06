import sys
import types

import pytest
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    stub = types.ModuleType("rain_model")
    stub.predict_heavy_rain_probs = lambda a, b: {"regional_mean_ge_20mm": 0.02, "any_cell_ge_64_5mm": 0.01}
    stub.model_info = lambda: {"source": "v1", "trained_days": 302, "date_range": []}
    monkeypatch.setitem(sys.modules, "rain_model", stub)
    sw = types.ModuleType("storm_watch")
    sw.router = APIRouter()
    monkeypatch.setitem(sys.modules, "storm_watch", sw)
    import ml_outlook
    app = FastAPI()
    app.include_router(ml_outlook.router)
    return TestClient(app)


def test_about_page_states_the_limits(client, monkeypatch):
    monkeypatch.delenv("CONTACT_EMAIL", raising=False)
    r = client.get("/about")
    assert r.status_code == 200
    for phrase in ("not an official warning", "does <strong>not</strong> predict floods", "OpenStreetMap", "Groundsource", "/stop"):
        assert phrase in r.text
    assert "mailto:" not in r.text


def test_about_page_shows_contact_when_configured(client, monkeypatch):
    monkeypatch.setenv("CONTACT_EMAIL", "team@example.org")
    assert "mailto:team@example.org" in client.get("/about").text


def test_health_reports_degraded_without_a_database(client):
    r = client.get("/health")
    body = r.json()
    assert r.status_code == 503 and body["status"] == "degraded"
    assert set(body) == {"status", "database", "redis", "forecast_age_seconds"}


def test_citizen_page_links_to_about_and_keeps_its_disclaimer(client):
    html = client.get("/citizen/v2").text
    assert 'href="/about"' in html and "not an official warning" in html.lower()
