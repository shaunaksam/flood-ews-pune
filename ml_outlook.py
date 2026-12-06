import os
import time
from pathlib import Path
from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse, Response

router = APIRouter()

ROOT = Path(__file__).resolve().parent
CV_PATH = ROOT / "data" / "processed" / "rain_model_cv_predictions_v1.csv"
BAND_WATCH = 0.25
BAND_HIGH = 0.50
UPSTREAM_ELEVATED = 0.30
EVENT_LABELS = {
    "2024-07-25": "Jul 2024: flooding and dam release (25 Jul)",
    "2024-08-25": "Aug 2024: flash-flood warning (25 Aug)",
    "2025-08-20": "Aug 2025: heavy rain and dam release (20 Aug)",
}
_fetcher = None
_cv = None
_wcache = {"t": 0.0, "v": None}


def register_fetcher(fn):
    global _fetcher
    _fetcher = fn


def get_weather(max_age=90):
    now = time.time()
    if _wcache["v"] is not None and now - _wcache["t"] < max_age:
        return _wcache["v"]
    if _fetcher is None:
        raise RuntimeError("Forecast source not registered.")
    v = _fetcher()
    if isinstance(v, dict) and not v.get("error"):
        _wcache["t"] = now
        _wcache["v"] = v
    return v


def _band(p):
    if p >= BAND_HIGH:
        return "High"
    if p >= BAND_WATCH:
        return "Watch"
    return "Low"


def _pct(p):
    n = int(round(p * 100))
    return n, ("under 1%" if n == 0 else f"{n}%")


def _package(p_local, p_up, local24, upstream24, model):
    n, label = _pct(p_local)
    out = {
        "available": True,
        "heavy_rain_chance": {
            "meaning": "regional average of 20 mm or more in the day",
            "probability": round(p_local, 3),
            "percent": n,
            "percent_label": label,
            "band": _band(p_local),
        },
        "upstream_heavy_rain_chance": None,
        "inputs": {"local_24h_mm": float(local24), "upstream_max_24h_mm": float(upstream24)},
        "model": model,
        "note": "Learned from archived forecasts vs observed rain (about 300 days, 2024-25). Estimates the chance of heavy rain, not of flooding. Not an official warning.",
    }
    if p_up is not None:
        un, ul = _pct(p_up)
        out["upstream_heavy_rain_chance"] = {
            "meaning": "any western or dam-side grid cell at 64.5 mm or more",
            "probability": round(p_up, 3),
            "percent": un,
            "percent_label": ul,
            "elevated": bool(p_up >= UPSTREAM_ELEVATED),
        }
    return out


def _line(out):
    hr = out["heavy_rain_chance"]
    line = f"Heavy-rain outlook (experimental, learned from past forecasts): {hr['percent_label']} chance of 20 mm+ regional rain in 24 h ({hr['band']})."
    up = out.get("upstream_heavy_rain_chance")
    if up and up["elevated"]:
        line += f" Dam-side heavy-rain chance {up['percent_label']}."
    return line


V2_PATH = ROOT / "models" / "rain_prob_v2.joblib"
V3_PATH = ROOT / "models" / "rain_prob_v3_circles.joblib"
GRID = [(lat, lon) for lat in (18.25, 18.5, 18.75) for lon in (73.5, 73.75, 74.0)]
_v2 = {"loaded": False, "bundle": None}
_v3 = {"loaded": False, "bundle": None}
_v4 = {"loaded": False, "bundle": None}
_mm = {"t": 0.0, "v": None}


def _load_v2():
    if not _v2["loaded"]:
        _v2["loaded"] = True
        try:
            import joblib
            _v2["bundle"] = joblib.load(V2_PATH) if V2_PATH.exists() else None
        except Exception:
            _v2["bundle"] = None
    return _v2["bundle"]


def _load_v3():
    if not _v3["loaded"]:
        _v3["loaded"] = True
        try:
            import joblib
            _v3["bundle"] = joblib.load(V3_PATH) if V3_PATH.exists() else None
        except Exception:
            _v3["bundle"] = None
    return _v3["bundle"]


def _load_v4():
    if not _v4["loaded"]:
        _v4["loaded"] = True
        try:
            import joblib
            path = ROOT / "models" / "rain_prob_v4_sat.joblib"
            _v4["bundle"] = joblib.load(path) if path.exists() else None
        except Exception:
            _v4["bundle"] = None
    return _v4["bundle"]


def multimodel_features(max_age=900):
    b = _load_v2() or _load_v3()
    if not b or not b.get("fits"):
        return None
    now = time.time()
    if _mm["v"] is not None and now - _mm["t"] < max_age:
        return _mm["v"]
    import numpy as np
    import requests
    from datetime import datetime, timezone
    models = list(b["models_used"])
    params = {
        "latitude": ",".join(str(c[0]) for c in GRID), "longitude": ",".join(str(c[1]) for c in GRID),
        "hourly": "precipitation", "models": ",".join(models), "forecast_days": 2, "timezone": "GMT",
    }
    r = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=25)
    r.raise_for_status()
    data = r.json()
    data = data if isinstance(data, list) else [data]
    if len(data) != len(GRID):
        return None
    start = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    per_model = {}
    for m in models:
        sums = []
        for loc in data:
            h = loc.get("hourly") or {}
            key = f"precipitation_{m}" if f"precipitation_{m}" in h else ("precipitation" if len(models) == 1 else None)
            if key is None:
                sums = None
                break
            idx = next((i for i, t in enumerate(h["time"]) if datetime.fromisoformat(t).replace(tzinfo=timezone.utc) >= start), None)
            vals = [v for v in (h[key][idx: idx + 24] if idx is not None else []) if v is not None]
            if len(vals) < 20:
                sums = None
                break
            sums.append(float(sum(vals)))
        if sums:
            per_model[m] = sums
    if len(per_model) < 4:
        return None
    loc_m = {m: float(np.mean(v)) for m, v in per_model.items()}
    west_m = {m: float(max(v[i] for i, c in enumerate(GRID) if c[1] <= 73.55)) for m, v in per_model.items()}
    al, aw = np.array(list(loc_m.values())), np.array(list(west_m.values()))
    first = next(iter(per_model))
    out = {
        "mean_local": float(al.mean()), "max_local": float(al.max()), "std_local": float(al.std()),
        "mean_west": float(aw.mean()), "max_west": float(aw.max()), "frac_ge10": float((al >= 10).mean()),
        "base_local": loc_m[first], "base_west": west_m[first],
        "n_models": len(per_model), "n_ge10": int((al >= 10).sum()), "by_model": {k: round(v, 1) for k, v in loc_m.items()},
    }
    _mm["t"], _mm["v"] = now, out
    return out


def compute_outlook(weather):
    try:
        local24 = weather.get("forecast_24h_mm")
        upstream_ok = bool(weather.get("upstream_forecast_available")) and not weather.get("upstream_error")
        upstream24 = weather.get("upstream_max_forecast_24h_mm") if upstream_ok else None
        if local24 is None or upstream24 is None:
            return {"available": False, "reason": "Forecast inputs incomplete; no estimate shown."}
        from rain_model import predict_heavy_rain_probs, model_info
        probs = predict_heavy_rain_probs(local24, upstream24)
        info = dict(model_info())
        info["engine"] = "v1"
        ens = None
        sat = None
        try:
            ens = multimodel_features()
            import numpy as np
            # Try v3 (gauge-trained) first, fall back to v2 (grid-trained)
            for ver, loader, label in [("v3", _load_v3, "Pune city+Haveli gauges (Maharain), 2024-2025"), ("v2", _load_v2, "IMD rainfall, 2024-2025")]:
                b = loader()
                if not ens or not b:
                    continue
                p2 = {}
                for tname, spec in b["fits"].items():
                    X = np.log1p(np.array([[max(float(ens.get(f, 0.0)), 0.0) for f in spec["features"]]]))
                    p2[tname] = float(spec["model"].predict_proba(X)[0, 1])
                key = "gauge_mean_ge_20mm" if ver == "v3" else "regional_mean_ge_20mm"
                if key in p2:
                    probs = {**probs, **p2, "regional_mean_ge_20mm": p2[key]}
                    info.update({"engine": ver,
                                 "source": f"Average of {ens['n_models']} forecast models (Open-Meteo) trained on {label}",
                                 "trained_days": b.get("trained_days", 239),
                                 "date_range": b.get("date_range", [])})
                    break
            else:
                ens = None
            b4 = _load_v4()
            if b4 and ens and info.get("engine") in ("v3", "v2"):
                from storm_image import latest_features
                sat = latest_features()
                if sat:
                    feats = {**ens, **sat}
                    x = [float(feats[f]) for f in b4["features"]]
                    x = [float(np.log1p(max(v, 0.0))) if f in b4["log1p"] else v for f, v in zip(b4["features"], x)]
                    probs["regional_mean_ge_20mm"] = float(b4["model"].predict_proba([x])[0, 1])
                    info.update({"engine": "v4", "source": f"Average of {ens['n_models']} forecast models plus Himawari-9 satellite cloud, trained against Pune gauges",
                                 "trained_days": b4.get("trained_days"), "date_range": b4.get("date_range", [])})
        except Exception:
            ens = None
            sat = None
        p_local = probs.get("regional_mean_ge_20mm")
        if p_local is None:
            return {"available": False, "reason": "Model not available."}
        out = _package(p_local, probs.get("any_cell_ge_64_5mm"), local24, upstream24, info)
        if info.get("engine") == "v2":
            out["note"] = f"Learned from archived forecasts of {ens['n_models']} models compared with observed rain (about {info.get('trained_days')} days, 2024 to 2025). Estimates the chance of heavy rain, not of flooding. Not an official warning."
        if ens:
            out["ensemble"] = {k: ens[k] for k in ("n_models", "n_ge10", "mean_local", "by_model")}
        if sat and info.get("engine") == "v4":
            out["satellite"] = {k: sat[k] for k in ("pune_cold_frac", "ghats_cold_frac", "region_cold_frac", "min_k_150", "slot_utc")}
        return out
    except Exception as exc:
        return {"available": False, "reason": f"Estimate unavailable: {type(exc).__name__}"}


def telegram_line(weather):
    out = compute_outlook(weather)
    return _line(out) if out.get("available") else ""


def _load_cv():
    global _cv
    if _cv is None:
        import pandas as pd
        df = pd.read_csv(CV_PATH, parse_dates=["date"])
        df["key"] = df["date"].dt.strftime("%Y-%m-%d")
        _cv = df
    return _cv


def _label(key, row):
    if key in EVENT_LABELS:
        return EVENT_LABELS[key]
    day = row["date"].strftime("%d %b %Y")
    return f"Heavy-rain day, {day}" if row["obs_mean"] >= 10 else f"Quiet day, {day}"


@router.get("/ml/replay/events")
def ml_replay_events():
    try:
        df = _load_cv()
    except Exception:
        return JSONResponse(status_code=503, content={"available": False, "reason": "Replay data not found. Run train_rain_model.py first."})
    items = []
    for key in EVENT_LABELS:
        hit = df[df["key"] == key]
        if len(hit):
            items.append({"date": key, "label": EVENT_LABELS[key]})
    extras = df[~df["key"].isin(EVENT_LABELS)].sort_values("obs_mean", ascending=False).head(4)
    for _, r in extras.iterrows():
        items.append({"date": r["key"], "label": _label(r["key"], r)})
    quiet = df[(df["obs_mean"] < 1.0) & (df["local24_mm"] < 1.0) & (~df["key"].isin(EVENT_LABELS))]
    if len(quiet):
        r = quiet.iloc[len(quiet) // 2]
        items.append({"date": r["key"], "label": _label(r["key"], r)})
    return {"available": True, "events": items}


@router.get("/ml/replay")
def ml_replay(date: str):
    try:
        df = _load_cv()
    except Exception:
        return JSONResponse(status_code=503, content={"available": False, "reason": "Replay data not found."})
    hit = df[df["key"] == date]
    if hit.empty:
        return JSONResponse(status_code=404, content={"available": False, "reason": "Date not in replay data."})
    r = hit.iloc[0]
    p_local = r.get("p_regional_mean_ge_20mm")
    p_up = r.get("p_any_cell_ge_64_5mm")
    if p_local != p_local:
        return JSONResponse(status_code=503, content={"available": False, "reason": "No stored estimate for that day."})
    p_up = None if p_up != p_up else float(p_up)
    try:
        from rain_model import model_info
        info = model_info()
    except Exception:
        info = {}
    out = _package(float(p_local), p_up, r["local24_mm"], r["upstream24_mm"], info)
    out["replay"] = True
    out["date"] = date
    out["label"] = _label(date, r)
    out["actual"] = {"regional_mean_mm": round(float(r["obs_mean"]), 1), "highest_cell_mm": round(float(r["obs_max"]), 1)}
    out["message_preview"] = _line(out)
    out["note"] = "Replay of a past day from stored forecasts. The estimate was made with that month hidden from the model. Nothing is sent to anyone."
    return out


@router.get("/ml/outlook")
def ml_outlook():
    if _fetcher is None:
        return JSONResponse(status_code=503, content={"available": False, "reason": "Forecast source not registered."})
    try:
        weather = get_weather()
    except Exception as exc:
        return JSONResponse(status_code=503, content={"available": False, "reason": f"Forecast unavailable: {type(exc).__name__}"})
    if not isinstance(weather, dict) or weather.get("error"):
        return JSONResponse(status_code=503, content={"available": False, "reason": "Forecast unavailable; no estimate shown."})
    out = compute_outlook(weather)
    out["fetched_at_local"] = weather.get("fetched_at_local")
    return out


WIDGET_JS = r"""
(() => {
  const anchor = document.querySelector("main .card");
  if (!anchor || document.getElementById("mlCard")) return;
  const card = document.createElement("section");
  card.className = "card"; card.id = "mlCard"; card.setAttribute("aria-live", "polite");
  card.innerHTML = '<h2 id="mlHead">Chance of heavy rain · next 24 hours</h2><div class="status"><span id="mlDot" class="dot"></span><div><p id="mlTitle" class="statusTitle">Checking…</p><p id="mlText" class="statusText"></p></div></div><p id="mlUp" class="muted small"></p><details style="margin-top:10px"><summary class="link" style="cursor:pointer">Technical details</summary><div id="mlDetail" class="officialDetail small" style="white-space:pre-line"></div></details><div style="margin-top:14px;padding-top:12px;border-top:1px solid rgba(120,140,150,.25)"><label class="muted small" for="mlSel">Demo: replay a past event</label><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px"><select id="mlSel" style="flex:1;min-width:200px;padding:9px 10px;border-radius:10px;border:1px solid rgba(120,140,150,.45);font:inherit;background:#fff;color:inherit"></select><button id="mlGo" type="button" style="padding:9px 14px;border-radius:10px;border:0;background:#0f6b73;color:#fff;font:inherit;font-weight:700;cursor:pointer">Replay</button><button id="mlLive" type="button" style="padding:9px 14px;border-radius:10px;border:1px solid rgba(120,140,150,.45);background:transparent;color:inherit;font:inherit;font-weight:700;cursor:pointer;display:none">Back to live</button></div></div>';
  anchor.after(card);
  const $ = id => document.getElementById(id);
  const TEXT = {
    Low: ["good", "Heavy rain across Pune looks unlikely in the next 24 hours. Keep an eye on updates."],
    Watch: ["watch", "Carry rain gear, avoid known waterlogging spots and check updates before travelling."],
    High: ["bad", "Plan travel carefully, avoid underpasses and riverside roads, and follow official updates."]
  };
  const PAST = {
    Low: ["good", "Heavy rain across Pune looked unlikely."],
    Watch: ["watch", "Advice would have been: carry rain gear, avoid waterlogging spots, check updates."],
    High: ["bad", "Advice would have been: plan travel carefully, avoid underpasses and riverside roads."]
  };
  function render(d, replay) {
    const h = d.heavy_rain_chance, t = (replay ? PAST : TEXT)[h.band], u = d.upstream_heavy_rain_chance, m = d.model || {};
    $("mlHead").textContent = replay ? "REPLAY · " + d.label : "Chance of heavy rain · next 24 hours";
    $("mlDot").className = "dot " + t[0];
    $("mlTitle").textContent = h.band + " chance of heavy rain (" + h.percent_label + ")";
    let text = t[1];
    if (replay) text += " What actually fell: regional average " + d.actual.regional_mean_mm + " mm, wettest area " + d.actual.highest_cell_mm + " mm.";
    $("mlText").textContent = text;
    const upText = u && u.elevated ? "Heavy rain is also possible in the hills and dam areas (" + u.percent_label + "). This does not confirm dam releases or flooding." : "";
    $("mlUp").textContent = replay ? (upText ? upText + " " : "") + "This is a past day, not today's forecast. Nothing was sent to anyone." : upText;
    const lines = [
      (replay ? "Forecast on that day: " : "Forecast used: ") + "city average " + d.inputs.local_24h_mm.toFixed(1) + " mm, highest upstream point " + d.inputs.upstream_max_24h_mm.toFixed(1) + " mm (24 h).",
      "Chance of regional average of 20 mm or more: " + h.percent_label + ".",
      u ? "Chance of any dam-side area at 64.5 mm or more: " + u.percent_label + "." : "",
      "Model: simple logistic regression trained on " + m.trained_days + " days (" + (m.date_range || []).join(" to ") + ").",
      replay ? "Alert line that would have been included: " + d.message_preview : "",
      d.note
    ];
    $("mlDetail").textContent = lines.filter(Boolean).join("\n");
    $("mlLive").style.display = replay ? "inline-block" : "none";
  }
  async function load() {
    try {
      const r = await fetch("/ml/outlook", {cache: "no-store"});
      const d = await r.json();
      if (!r.ok || !d.available) throw new Error(d.reason || "unavailable");
      render(d, false);
    } catch (e) {
      $("mlHead").textContent = "Chance of heavy rain · next 24 hours";
      $("mlDot").className = "dot";
      $("mlTitle").textContent = "Heavy-rain estimate unavailable";
      $("mlText").textContent = "Use the forecast above and check official updates.";
      $("mlUp").textContent = ""; $("mlDetail").textContent = ""; $("mlLive").style.display = "none";
    }
  }
  async function replay() {
    const v = $("mlSel").value;
    if (!v) return;
    try {
      const r = await fetch("/ml/replay?date=" + encodeURIComponent(v), {cache: "no-store"});
      const d = await r.json();
      if (!r.ok || !d.available) throw new Error(d.reason || "unavailable");
      render(d, true);
    } catch (e) {
      $("mlTitle").textContent = "Replay unavailable";
      $("mlText").textContent = String(e.message || e);
    }
  }
  async function loadEvents() {
    try {
      const r = await fetch("/ml/replay/events", {cache: "no-store"});
      const d = await r.json();
      if (!r.ok || !d.available) throw new Error(d.reason || "none");
      d.events.forEach(ev => { const o = document.createElement("option"); o.value = ev.date; o.textContent = ev.label; $("mlSel").appendChild(o); });
    } catch (e) {
      const o = document.createElement("option"); o.value = ""; o.textContent = "Replay data not found"; $("mlSel").appendChild(o); $("mlGo").disabled = true;
    }
  }
  $("mlGo").addEventListener("click", replay);
  $("mlLive").addEventListener("click", load);
  const btn = document.getElementById("refreshBtn");
  if (btn) btn.addEventListener("click", () => setTimeout(load, 300));
  loadEvents();
  load();
})();
"""


@router.get("/ml/widget.js")
def ml_widget():
    return Response(content=WIDGET_JS, media_type="application/javascript", headers={"Cache-Control": "no-store"})


@router.get("/citizen/v2", response_class=HTMLResponse)
def citizen_v2():
    from citizen_v2 import PAGE_HTML
    return HTMLResponse(content=PAGE_HTML, headers={"Cache-Control": "no-store"})


from ml_map import router as _map_router
from storm_watch import router as _storm_router

router.include_router(_map_router)
router.include_router(_storm_router)
ABOUT_HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>About · Pune Rain &amp; Safety</title>
<style>:root{color-scheme:light dark}body{font:16px/1.55 system-ui,sans-serif;max-width:46rem;margin:0 auto;padding:1.5rem 1rem 3rem}h1{font-size:1.5rem}h2{font-size:1.1rem;margin-top:1.8rem}a{color:inherit}li{margin:.35rem 0}.fine{opacity:.75;font-size:.9rem}</style></head><body>
<p><a href="/citizen/v2">&larr; Back to the rain advisory</a></p>
<h1>About Pune Rain &amp; Safety</h1>
<p>A student prototype that estimates the chance of heavy rain in Pune and shows which wards tend to report waterlogging. It is built for learning and research. <strong>It is not an official warning.</strong> During severe weather, follow IMD and local authorities.</p>
<h2>What it does and does not do</h2>
<ul><li>It estimates the chance of heavy rain from several weather forecast models, calibrated against Pune rain-gauge records from 2024 to 2025.</li>
<li>It does <strong>not</strong> predict floods. The ward map shows where news-reported local floods have been more common, per unit area.</li>
<li>The satellite view shows cloud-top temperature, not rain. In our tests it did not reliably tell rainy days from dry ones.</li>
<li>Resident reports are anonymous and unverified.</li></ul>
<h2>Data sources and credits</h2>
<ul>
<li>Weather forecasts: <a href="https://open-meteo.com/">Open-Meteo</a> (CC BY 4.0, non-commercial use).</li>
<li>Satellite imagery: Himawari-9 (JMA), distributed by NOAA through the AWS Open Data programme.</li>
<li>Past flood reports: Google Groundsource dataset (CC BY 4.0), built from news reports; reporting volume grows strongly toward recent years.</li>
<li>Rain gauges: Maharain, Department of Agriculture, Government of Maharashtra (historical daily circle data, 2024 to 2025).</li>
<li>India Meteorological Department: gridded rainfall for model training; official status links on the main page. IMD data is not republished here.</li>
<li>Ward boundaries: Pune Municipal Corporation. Rivers: &copy; OpenStreetMap contributors (ODbL). Terrain: SRTM via OpenTopography.</li>
<li>Coastlines and borders on the satellite map: Natural Earth (public domain).</li></ul>
<h2>Privacy</h2>
<ul><li>Resident reports store only the ward, a severity or intensity, a time, and a one-way code made from your chat identifier. No name, phone number or exact location is kept.</li>
<li>If you subscribe to the Telegram bot, your chat identifier and chosen ward are stored so alerts can reach you. Send /stop to the bot to delete your subscription.</li>
<li>The page finds your ward on your own device. Your location is not sent to the server by the page.</li>
<li>Alerts to subscribers are switched off unless the project owner approves them.</li></ul>
<h2>Known limits</h2>
<ul><li>The heavy-rain model was checked on about 100 days and 20 heavy-rain days. Small samples mean the percentages are rough.</li>
<li>Free forecast models under-predict intense local rain. On 2 November 2026 the forecast showed about 1 mm while IMD recorded 41.1 mm at Shivajinagar.</li>
<li>No live dam-release data was available.</li></ul>
__CONTACT__
<p class="fine">Version 1.0 · student project, MIT-WPU, Pune.</p></body></html>"""


@router.get("/about")
def about_page():
    contact = os.getenv("CONTACT_EMAIL", "").strip()
    block = f'<h2>Contact</h2><p><a href="mailto:{contact}">{contact}</a></p>' if contact else ""
    return HTMLResponse(ABOUT_HTML.replace("__CONTACT__", block), headers={"Cache-Control": "max-age=300"})


try:
    from storm_image import router as _storm_image_router
    router.include_router(_storm_image_router)
except Exception:
    pass
