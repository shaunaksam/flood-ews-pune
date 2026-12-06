import sys
import types
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest
import requests
from fastapi import APIRouter
from sklearn.linear_model import LogisticRegression

MODELS = ["ecmwf_ifs025", "gfs_seamless", "icon_seamless", "gem_global", "meteofrance_arpege_world", "cma_grapes_global", "jma_gsm"]


@pytest.fixture()
def mo(monkeypatch):
    stub = types.ModuleType("rain_model")
    stub.predict_heavy_rain_probs = lambda a, b: {"regional_mean_ge_20mm": 0.02, "any_cell_ge_64_5mm": 0.01}
    stub.model_info = lambda: {"source": "v1", "trained_days": 302, "date_range": ["2024-06-01", "2025-10-31"]}
    monkeypatch.setitem(sys.modules, "rain_model", stub)
    sw = types.ModuleType("storm_watch")
    sw.router = APIRouter()
    monkeypatch.setitem(sys.modules, "storm_watch", sw)
    import ml_outlook
    X = np.log1p(np.random.default_rng(1).gamma(0.5, 12, (300, 2)))
    y = (X[:, 0] > 2.7).astype(int)
    fit = lambda: {"model": LogisticRegression().fit(X, y), "features": ["mean_local", "mean_west"]}
    ml_outlook._v3.update({"loaded": True, "bundle": {"models_used": MODELS, "fits": {"gauge_mean_ge_20mm": fit(), "any_gauge_ge_65mm": fit()}, "trained_days": 239, "date_range": []}})
    ml_outlook._v2.update({"loaded": True, "bundle": None})
    ml_outlook._v4.update({"loaded": True, "bundle": None})
    ml_outlook._mm["v"] = None
    return ml_outlook


class Resp:
    status_code = 200

    def __init__(self, data):
        self._d = data

    def json(self):
        return self._d

    def raise_for_status(self):
        pass


def forecast(rain, models=MODELS):
    def fake(url, params=None, timeout=0):
        start = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(hours=5)
        t = [(start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(53)]
        return Resp([{"hourly": {"time": t, **{f"precipitation_{m}": [rain] * 53 for m in models}}} for _ in range(9)])
    return fake


WEATHER = {"forecast_24h_mm": 0.0, "upstream_forecast_available": True, "upstream_max_forecast_24h_mm": 0.0}


def test_uses_gauge_model_when_models_respond(mo, monkeypatch):
    monkeypatch.setattr(requests, "get", forecast(0.0))
    out = mo.compute_outlook(WEATHER)
    assert out["model"]["engine"] == "v3" and out["ensemble"]["n_models"] == 7


def test_heavy_forecast_raises_the_probability(mo, monkeypatch):
    monkeypatch.setattr(requests, "get", forecast(0.0))
    low = mo.compute_outlook(WEATHER)["heavy_rain_chance"]["probability"]
    mo._mm["v"] = None
    monkeypatch.setattr(requests, "get", forecast(2.0))
    assert mo.compute_outlook(WEATHER)["heavy_rain_chance"]["probability"] > low


def test_falls_back_when_network_is_down(mo, monkeypatch):
    def down(*a, **k):
        raise requests.ConnectionError("down")
    monkeypatch.setattr(requests, "get", down)
    out = mo.compute_outlook(WEATHER)
    assert out["model"]["engine"] == "v1" and "ensemble" not in out


def test_falls_back_when_too_few_models_respond(mo, monkeypatch):
    monkeypatch.setattr(requests, "get", forecast(1.0, MODELS[:2]))
    assert mo.compute_outlook(WEATHER)["model"]["engine"] == "v1"


def test_incomplete_inputs_give_no_estimate(mo):
    assert mo.compute_outlook({"forecast_24h_mm": None})["available"] is False
