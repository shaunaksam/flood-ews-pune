import json
import time

import numpy as np
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import storm_image as si

N = int(round(12 / si.STEP))


def field(**spots):
    bt = np.full((N, N), 290.0, np.float32)
    for (r0, r1, c0, c1), k in spots.values():
        bt[r0:r1, c0:c1] = k
    return bt


@pytest.mark.parametrize("p,g,r,expected", [((0, 0, 0), None, None, "CLEAR"), ((0, 0.05, 0.1), None, None, "WATCH"), ((0, 0, 0.3), None, None, "WATCH"), ((0.04, 0, 0), None, None, "ACTIVE")])
def test_alert_levels(p, g, r, expected):
    assert si.level_v2(*p) == expected


def test_motion_direction_and_speed():
    rng = np.random.default_rng(1)
    tex = rng.normal(0, 3, (N, N))
    yy, xx = np.mgrid[0:N, 0:N]

    def frame(i):
        bt = 290 + tex * 0.8
        return np.where(np.hypot(yy - 120, xx - (90 + i)) < 16, 205.0, bt).astype(np.float32)

    east = si.estimate_motion(frame(0), frame(3), 30)
    west = si.estimate_motion(frame(3), frame(0), 30)
    assert east["reliable"] and east["toward"] == "east" and 20 <= east["speed_kmh"] <= 30
    assert west["toward"] == "west"


def test_motion_is_not_invented_for_clear_sky():
    clear = np.full((N, N), 290.0, np.float32)
    assert si.estimate_motion(clear, clear, 30)["reliable"] is False


def test_cold_fraction_boxes():
    west, south, east, north = si.BOUNDS
    r0, r1 = int((north - 18.8) / si.STEP), int((north - 18.2) / si.STEP)
    c0, c1 = int((73.6 - west) / si.STEP), int((74.2 - west) / si.STEP)
    stats = si.box_stats(field(a=((r0, r1, c0, c1), 215.0)), si.PUNE_BOX)
    assert stats["cold_frac"] > 0.5 and stats["cold_213"] == 0.0 and stats["min_k"] == 215.0


def test_map_renders_a_png():
    png = si.render_map(field(a=((100, 150, 130, 190), 210.0)), "01 Jan 2027 10:00 IST", wards_path="missing.geojson")
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and len(png) > 20000


def test_calibration_job_resumes_after_a_crash(tmp_path, monkeypatch):
    csv = tmp_path / "maharain.csv"
    days = [d for d in __import__("pandas").date_range("2024-06-01", "2024-09-30")]
    rows = ["date,district,taluka,circle,taluka_normal_month_mm,rain_mm"]
    rows += [f"{d.date()},Pune,Pune city,City,100,{(i % 7) * 4.0}" for i, d in enumerate(days)]
    csv.write_text("\n".join(rows))
    monkeypatch.setattr(si, "MAHARAIN", csv)
    monkeypatch.setattr(si, "STATE_DIR", tmp_path)
    monkeypatch.setattr(si, "CAL_FILE", tmp_path / "storm_features.json")
    monkeypatch.setattr(si, "files_for_slot", lambda slot: ["k"] * 10)
    calls = {"n": 0, "crash": 12}

    def load(files):
        calls["n"] += 1
        if calls["n"] == calls["crash"]:
            raise SystemExit
        return field(a=((100, 150, 130, 190), 215.0))

    monkeypatch.setattr(si, "load_bt", load)
    client = TestClient((lambda a: (a.include_router(si.router), a)[1])(FastAPI()))
    first = client.get("/storm/calibrate/start?other_days=10").json()
    while si._cal["running"]:
        time.sleep(0.05)
    saved = json.loads(si.CAL_FILE.read_text())
    assert 0 < len(saved["rows"]) < first["days"] and saved["complete"] is False
    si._cal.update({"running": False, "rows": [], "done": 0, "total": 0})
    calls["crash"] = 10 ** 9
    second = client.get("/storm/calibrate/start?other_days=10").json()
    assert second["already_done"] == len(saved["rows"])
    while si._cal["running"]:
        time.sleep(0.05)
    final = json.loads(si.CAL_FILE.read_text())
    assert final["complete"] is True and len({r["date"] for r in final["rows"]}) == first["days"]
