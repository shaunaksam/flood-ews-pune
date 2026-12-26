PAGE_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>Pune Rain &amp; Safety</title>
<style>
:root{--bg:#f3f5f7;--card:#fff;--ink:#14212b;--muted:#566874;--line:#dde4e9;--accent:#0a7a74;--btnink:#fff;--low:#2e9d6c;--watch:#e0a01f;--high:#d6453d;--nodata:#cfd8de;--meterbg:#dde4e9}
@media (prefers-color-scheme:dark){:root{--bg:#0e161c;--card:#16222b;--ink:#e9eff3;--muted:#9db0bc;--line:#27373f;--accent:#46c6bc;--btnink:#052421;--nodata:#22313b;--meterbg:#2a3a44}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:640px;margin:0 auto;padding:10px 14px 36px}
.top{padding:10px 2px 4px}
.brand{font-weight:700;font-size:1.05rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:14px 0}
h1{font-size:1.9rem;line-height:1.2;margin:12px 0 6px}
h2{font-size:1.1rem;margin:0 0 10px}
h3{font-size:1.1rem;margin:0 0 6px}
p{margin:0 0 8px}
.muted,.sub,.small{color:var(--muted)}
.small{font-size:.9rem}
.sub{margin-bottom:12px}
.pill{display:inline-flex;align-items:center;gap:8px;margin:0;padding:5px 12px;border-radius:999px;background:var(--meterbg);font-size:.92rem;font-weight:600}
.pill i{width:10px;height:10px;border-radius:50%;background:var(--muted)}
body[data-band="Low"] .pill i{background:var(--low)}
body[data-band="Watch"] .pill i{background:var(--watch)}
body[data-band="High"] .pill i{background:var(--high)}
.meter{display:flex;gap:6px;margin:14px 0 4px}
.meter span{flex:1;height:10px;border-radius:5px;background:var(--meterbg)}
body[data-band="Low"] .meter span:nth-child(1){background:var(--low)}
body[data-band="Watch"] .meter span:nth-child(-n+2){background:var(--watch)}
body[data-band="High"] .meter span{background:var(--high)}
.meterLabels,.scale{display:flex;justify-content:space-between;font-size:.8rem;color:var(--muted)}
.chance{margin:10px 0 0;font-size:.95rem}
.updRow{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:16px;padding-top:14px;border-top:1px solid var(--line);color:var(--muted);font-size:.92rem}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:0 16px;border-radius:10px;border:1.5px solid var(--accent);background:transparent;color:var(--accent);font:inherit;font-weight:600;cursor:pointer;text-decoration:none}
.btn:hover{background:var(--accent);color:var(--btnink)}
.btn:disabled{opacity:.55;cursor:default}
.btn.primary{background:var(--accent);color:var(--btnink)}
.btn.small{min-height:38px;padding:0 12px;font-size:.92rem}
.gauge{height:12px;border-radius:6px;background:var(--meterbg);margin:10px 0 4px;overflow:hidden}
.gauge i{display:block;height:100%;width:0;background:var(--accent);border-radius:6px}
.scale span:nth-child(2){margin-left:8%}
.big{font-size:1.3rem;font-weight:700;margin:0}
.tips{margin:0;padding-left:1.2rem}
.tips li{margin:6px 0}
.banner{display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--accent);color:var(--btnink);border-radius:12px;padding:10px 14px;margin:10px 0;font-weight:600;flex-wrap:nowrap}
.banner span{min-width:0;flex:1 1 auto}
.banner[hidden]{display:none}
.banner .btn{background:var(--btnink);color:var(--accent);border-color:var(--btnink);min-height:36px;white-space:nowrap;flex:0 0 auto;padding:0 12px;font-size:.9rem}
.seg{display:inline-flex;background:var(--meterbg);border-radius:10px;padding:3px;margin-bottom:12px}
.seg button{border:0;background:transparent;color:var(--ink);font:inherit;font-size:.95rem;padding:8px 14px;border-radius:8px;cursor:pointer}
.seg button.on{background:var(--card);font-weight:700;box-shadow:0 1px 2px rgba(0,0,0,.18)}
.mapbox{position:relative;background:#0f1a20;border-radius:12px;overflow:hidden}
#mapSvg{display:block;width:100%;height:auto;aspect-ratio:1000/860;user-select:none}
.w{stroke:#0f1a20;stroke-width:.8;cursor:pointer}
#hlSel{fill:none;stroke:#fff;stroke-width:2.6;pointer-events:none}
#hlHover{fill:rgba(255,255,255,.14);stroke:#fff;stroke-width:1.2;pointer-events:none}
#riversG path{fill:none;stroke:#4aa3ff;stroke-opacity:.5;stroke-width:1.4;pointer-events:none}
#labelsG{pointer-events:none}
#labelsG text{fill:#fff;text-anchor:middle;paint-order:stroke;stroke:#000;dominant-baseline:middle}
.pin{stroke:#fff;stroke-width:1.2}
.ring{fill:none;stroke-width:2;opacity:.6}
.meDot{fill:#4aa3ff;stroke:#fff;stroke-width:1.5}
.mePulse{fill:rgba(74,163,255,.35)}
.mctl{position:absolute;top:10px;right:10px;display:flex;flex-direction:column;gap:6px}
.mctl button{width:38px;height:38px;border-radius:50%;border:0;background:rgba(0,0,0,.6);color:#fff;font-size:1.1rem;cursor:pointer}
.legend{position:absolute;left:10px;top:10px;display:inline-block;width:auto;background:rgba(0,0,0,.82);color:#fff;padding:5px 10px;border-radius:999px;font-size:.7rem;z-index:3;border:0;font-family:inherit;line-height:1.3;cursor:pointer;white-space:nowrap;box-sizing:border-box}
.legPop{position:absolute;left:10px;top:38px;width:140px;background:rgba(0,0,0,.88);color:#fff;padding:7px 10px;border-radius:8px;font-size:.72rem;z-index:3;box-sizing:border-box}
.legPop[hidden]{display:none}
.legbar{width:100%;height:6px;border-radius:3px;margin:3px 0 1px;background:linear-gradient(90deg,rgb(24,54,66),rgb(31,93,105),rgb(224,178,82),rgb(240,138,60),rgb(229,71,61))}
.legrow{display:flex;justify-content:space-between}
.tip{position:absolute;pointer-events:none;background:rgba(0,0,0,.85);color:#fff;padding:6px 10px;border-radius:8px;font-size:.85rem;max-width:210px;z-index:2}
.tip b{display:block}
.mapmsg{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;color:#cfe0e8;padding:20px}
.maptag{position:absolute;left:10px;top:66px;background:var(--accent);color:var(--btnink);font-size:.8rem;font-weight:700;padding:3px 10px;border-radius:999px;z-index:3}
.mapfoot{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:12px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
select{flex:1;min-width:180px;min-height:46px;padding:0 12px;border-radius:10px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font:inherit}
.facts{display:grid;grid-template-columns:1fr auto;gap:8px 14px;margin:12px 0 0;padding-top:12px;border-top:1px solid var(--line)}
.facts dt{color:var(--muted)}
.facts dd{margin:0;font-weight:600;text-align:right}
.hint{color:var(--muted);margin:12px 0 0}
.sat img{display:block;width:100%;border-radius:10px;margin:10px 0}
.sat .btn{margin-top:2px}
details summary{cursor:pointer;font-weight:700;font-size:1.1rem}
details ol{padding-left:1.2rem;margin:12px 0}
details li{margin:6px 0}
.example{margin-top:14px;padding-top:14px;border-top:1px solid var(--line)}
.alertline{background:var(--meterbg);border-radius:10px;padding:10px 12px;margin:10px 0;font-weight:600}
.foot{text-align:center;color:var(--muted);font-size:.88rem;margin:22px 0 0}
.foot a{color:inherit}
a{color:var(--accent)}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
[hidden]{display:none!important}
</style>
</head>
<body data-band="none">
<div class="wrap">
  <header class="top"><span class="brand">Pune Rain &amp; Safety</span></header>

  <div class="banner" id="banner" hidden><span id="bannerText"></span><button class="btn" id="bannerBack" type="button">Back</button></div>

  <section class="card" id="heroCard" aria-live="polite">
    <p class="pill" id="pill"><i></i><span id="pillText">Checking...</span></p>
    <h1 id="headline">Checking the forecast...</h1>
    <p class="sub" id="subline"></p>
    <div class="meter" id="meter" role="img" aria-label="Chance of heavy rain"><span></span><span></span><span></span></div>
    <div class="meterLabels"><span>Low</span><span>Medium</span><span>High</span></div>
    <p class="chance" id="chance"></p>
    <div class="updRow"><span id="updated"></span><button class="btn" id="refreshBtn" type="button">&#8635; Refresh</button></div>
  </section>

  <section class="card" id="rainCard">
    <h2>Rain expected in the next 24 hours</h2>
    <p class="big" id="rainWord">--</p>
    <div class="gauge" aria-hidden="true"><i id="gaugeFill"></i></div>
    <div class="scale" aria-hidden="true"><span>None</span><span>Light</span><span>Heavy</span></div>
    <p class="small" id="rainMm">Average across Pune.</p>
  </section>

  <section class="card" id="obsCard" hidden>
    <h2>Rain recorded</h2>
    <dl class="facts" id="obsRows"></dl>
    <p class="small" id="obsNote"></p>
  </section>

  <section class="card">
    <h2>What to do</h2>
    <ul class="tips" id="tips"></ul>
  </section>

  <section class="card" id="mapCard">
    <h2>Pune map</h2>
    <div class="seg" role="group" aria-label="Map view">
      <button type="button" class="on" data-mode="now">Today</button>
      <button type="button" data-mode="learned">Flood-prone areas</button>
    </div>
    <div class="mapbox" id="mapBox">
      <svg id="mapSvg" viewBox="0 0 1000 860" role="img" aria-label="Map of Pune areas"></svg>
      <div class="mapmsg" id="mapMsg">Loading map...</div>
      <span class="maptag" id="mapTag" hidden>Example</span>
      <div class="mctl">
        <button type="button" id="zIn" aria-label="Zoom in">+</button>
        <button type="button" id="zOut" aria-label="Zoom out">&minus;</button>
        <button type="button" id="zFit" aria-label="Show the whole city">&#10530;</button>
        <button type="button" id="locate" aria-label="Find my area">&#9678;</button>
      </div>
      <button type="button" class="legend" id="legToggle" aria-expanded="false"><span id="legCap">Risk today</span> <span aria-hidden="true">ⓘ</span></button>
      <div class="legPop" id="legPop" hidden><div class="legbar"></div><div class="legrow"><span id="legLow">Lower</span><span id="legHigh">Higher</span></div></div>
      <div class="tip" id="mapTip" hidden></div>
    </div>
    <div class="mapfoot">
      <span class="small" id="repText">No resident reports right now.</span>
      <a class="btn small" id="repLink" href="#" target="_blank" rel="noopener" hidden>Report rain or flooding on Telegram</a>
    </div>
    <p class="small" id="mapNote" style="margin-top:10px"></p>
  </section>

  <section class="card" id="areaCard">
    <h2>Your area</h2>
    <div class="row">
      <select id="ward" aria-label="Choose your area"><option value="">Choose your area</option></select>
      <button class="btn" id="locate2" type="button">Use my location</button>
    </div>
    <div id="wardPanel"></div>
  </section>

  <section class="card sat" id="swCard">
    <h2>Satellite view</h2>
    <p id="swTitle">Loading...</p>
    <img id="swImg" src="/storm/map" alt="Satellite image of clouds over Pune and the Western Ghats" style="display:none" loading="lazy">
    <button type="button" class="btn small" id="swLoopBtn">&#9654; Play 3-hour loop</button>
    <p class="small" id="swLoopNote" style="margin-top:8px"></p>
    <p class="small" id="swNote"></p>
  </section>

  <section class="card">
  <details id="how">
    <summary>🌦️How does this work?</summary>

    <p>Here's how we turn weather data into a picture of what's happening across Pune:</p>

    <ol>
      <li><b>We check the forecasts.</b> We read rainfall forecasts from multiple weather models to get a broader picture.</li>
      <li><b>We look at Pune's rain history.</b> We compare forecast patterns with historical rainfall records to estimate the likelihood of heavy rain.</li>
      <li><b>We highlight areas to watch.</b> The map shows estimated rainfall risk alongside wards with factors associated with waterlogging.</li>
      <li><b>We listen to residents too.</b> Reports shared through Telegram can add on-the-ground information that weather forecasts may miss.</li>
    </ol>

    <p class="small">
      A work in progress, built for Pune.
    </p>

    <div class="example">
      <p><b>Take a look at a past day</b></p>
      <p class="small">
        Curious what the dashboard would have shown earlier? Pick a date and replay the available historical data. It's only a preview — no alerts are sent.
      </p>
      <div class="row">
        <select id="replaySel" aria-label="Choose a past day"></select>
        <button class="btn" id="replayGo" type="button">▶ Show me</button>
      </div>
    </div>
  </details>
</section>

  <section class="card" id="officialCard">
    <h2>Official information</h2>
    <p>For official forecasts and warnings, refer to the India Meteorological Department (IMD).</p>
    <div class="alertline" id="imdAlert" hidden></div>
    <a class="btn" href="https://mausam.imd.gov.in/" target="_blank" rel="noopener">Open IMD</a>
  </section>

  <p class="foot">Not an official warning. <a href="/about">About, data sources and privacy</a></p>
</div>
<script>
(function () {
  "use strict";
  const OBS = {stations: [], source: ""};
  const SW = {available: false, level: "CLEAR", slot: "", upFrac: 0, puneFrac: 0, minBT: 0, note: ""};
  const REP = {wards: {}, total: 0, bot: null, rain: {}, rainTotal: 0, rainRecent: {people: 0, wards: 0}};
  const RAIN_WORDS = {1: "light rain", 2: "steady rain", 3: "heavy downpour"};
  const REP_COLORS = {1: "#f2c14e", 2: "#f08a3c", 3: "#e5473d"};
  const MAP = {shape: null, scores: null, replay: false, mode: "now", sel: null, k: 1, tx: 0, ty: 0, W: 1000, H: 860, proj: null, paths: new Map(), bbox: new Map(), d: new Map(), promise: null, moved: false, me: null, note: ""};
  const NS = "http://www.w3.org/2000/svg";
  const RAMP = [[0, [24, 54, 66]], [0.15, [31, 93, 105]], [0.35, [224, 178, 82]], [0.6, [240, 138, 60]], [1, [229, 71, 61]]];

  const $ = id => document.getElementById(id);
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const state = {fc: null, ml: null, wards: [], imd: null, replay: null};
  const num = v => (v === null || v === undefined || v === "" || !Number.isFinite(Number(v))) ? null : Number(v);
  const mm = v => num(v) === null ? "-" : Number(v).toFixed(1);
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const timeOnly = v => { if (!v) return null; const d = new Date(v); return isNaN(d) ? null : d.toLocaleTimeString("en-IN", {hour: "numeric", minute: "2-digit"}); };
  const dateTime = v => { if (!v) return null; const d = new Date(v); return isNaN(d) ? String(v) : d.toLocaleString("en-IN", {day: "numeric", month: "short", hour: "numeric", minute: "2-digit"}); };
  async function getJson(url) { const r = await fetch(url, {cache: "no-store"}); const d = await r.json().catch(() => { throw new Error("bad response"); }); if (!r.ok) { const e = new Error(d && d.reason || "failed"); e.data = d; throw e; } return d; }
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };

  const levelWord = (l, s) => { const w = l ? String(l).toLowerCase() : (s === null || s === undefined ? "" : s < 0.4 ? "low" : s < 0.6 ? "elevated" : "high"); return w === "low" || w === "guarded" ? "Low" : w === "elevated" || w === "moderate" ? "Moderate" : w ? "High" : "Unknown"; };
  const proneWord = v => v === null || v === undefined ? "Not known" : v >= 0.75 ? "Often reported" : v >= 0.4 ? "Sometimes reported" : "Rarely reported";
  const rainWord = v => { const n = num(v); return n === null ? "No estimate" : n < 0.5 ? "No rain expected" : n < 2.5 ? "Very light rain" : n < 15.6 ? "Light rain" : n < 64.5 ? "Moderate rain" : "Heavy rain"; };

  const TIPS = {
  dry: [
    "Looks like a quiet day on the rain front. Enjoy it!",
    "No significant rain signal right now. Still, keep an eye on the sky.",
    "A relatively dry spell ahead. Check back later for fresh updates."
  ],

  Low: [
    "Rain chances look low for now. An umbrella is always a safe bet.",
    "Nothing too concerning on the rain front. Have a good day!",
    "You should be okay for now, but do check again before heading out."
  ],

  Watch: [
    "Rain might interrupt your plans. Keep your raincoat handy!",
    "Heading out? Allow a little extra travel time today.",
    "Watch out for waterlogged roads and low-lying underpasses."
  ],

  High: [
    "Heavy rain could make travel difficult. Avoid waterlogged roads and underpasses.",
    "Take extra care today. Stay away from flooded streets and riverside areas.",
    "Not the best time for an unnecessary trip. Stay safe and keep checking updates."
  ],

  none: [
    "We're unable to estimate the current risk just yet. Check back soon.",
    "Our forecast data isn't available right now. Check official IMD updates before travelling.",
    "No reliable estimate at the moment. We'd rather be honest than guess!"
  ]
};

  function applyHero(h) {
    document.body.dataset.band = h.tint || "none";
    $("headline").textContent = h.headline;
    $("subline").textContent = h.sub;
    $("pillText").textContent = /chance$/.test(h.chip) ? h.chip + " of heavy rain" : h.chip;
    $("meter").setAttribute("aria-label", h.aria);
    $("chance").textContent = h.label ? "Chance of heavy rain in the next 24 hours: " + h.label : "";
    const tips = TIPS[h.tips] || TIPS.none;
    $("tips").replaceChildren(...tips.concat(["Never walk or drive through floodwater."]).map(t => el("li", t)));
  }

  function liveHero() {
    const f = state.fc, ml = state.ml;
    const input = f && f.inputs || {};
    const reasons = (f && f.advisory_preview && f.advisory_preview.trigger_reason_codes) || [];
    const watch = reasons.includes("LOCAL_RAINFALL_WATCH") || reasons.includes("UPSTREAM_CATCHMENT_RAIN_WATCH");
    const city24 = num(input.average_forecast_24h_mm);
    const hc = ml && ml.available ? ml.heavy_rain_chance : null;
    const band = hc ? hc.band : null;
    const label = hc ? hc.percent_label : null;
    let headline, sub, tint, chip, tips;
    if (watch) {
      headline = "Rain watch in effect"; sub = "Forecast rain is heavy enough in parts of Pune or its dam catchments to be worth watching. This is not an official warning.";
      tint = band === "High" ? "High" : "Watch"; chip = "Rain watch"; tips = band === "High" ? "High" : "Watch";
    } else if (band === "High") {
      headline = "Heavy rain is likely"; sub = "Plan travel carefully and avoid low-lying roads today."; tint = "High"; chip = "High chance"; tips = "High";
    } else if (band === "Watch") {
      headline = "Rain is on the way"; sub = "A good day to carry rain gear and allow extra travel time."; tint = "Watch"; chip = "Moderate chance"; tips = "Watch";
    } else if (band === "Low") {
      const dry = city24 !== null && city24 < 1;
      headline = dry ? "A dry day ahead" : "Light rain possible"; sub = "Heavy rain looks unlikely across Pune in the next 24 hours."; tint = "Low"; chip = "Low chance"; tips = dry ? "dry" : "Low";
    } else {
      headline = "Outlook unavailable"; sub = "No estimate right now. Please check official IMD updates."; tint = "none"; chip = "No estimate"; tips = "none";
    }
    const ob = OBS.stations.reduce((a, s) => !a || s.mm > a.mm ? s : a, null);
    if (ob && ob.mm >= 15 && (tint === "Low" || tint === "none")) {
      const heavy = ob.mm >= 30;
      headline = heavy ? "Heavy rain has fallen" : "Rain has fallen";
      sub = ob.station + " recorded " + ob.mm.toFixed(1) + " mm in the last 24 hours. " + (heavy ? "Expect waterlogging and slow traffic." : "Roads may be wet in places.");
      chip = heavy ? "Heavy rain recorded" : "Rain recorded";
      tint = ob.mm >= 60 ? "High" : heavy ? "Watch" : "Low";
      tips = tint === "none" ? "Low" : tint;
    }
    const rr = REP.rainRecent;
    if (rr && rr.people >= 3 && rr.wards >= 2 && (tint === "Low" || tint === "none") && headline !== "Heavy rain has fallen" && headline !== "Rain has fallen") {
      headline = "Residents report heavy rain";
      sub = rr.people + " residents in " + rr.wards + " areas report steady or heavy rain in the last 90 minutes. Not yet confirmed.";
      chip = "Resident reports"; tint = "Watch"; tips = "Watch";
    }
    if (SW.available && (SW.level === "ACTIVE" || SW.level === "WATCH") && (tint === "Low" || tint === "none")) {
      sub = sub + " The satellite view below shows storm clouds nearby, which do not always mean rain.";
    }
    return {headline, sub, tint, chip, tips, label, aria: "Chance of heavy rain in the next 24 hours: " + (label || "no estimate")};
  }

  function replayHero(d) {
    const hc = d.heavy_rain_chance;
    const map = {High: ["Heavy rain was likely", "High chance"], Watch: ["Rain was likely", "Moderate chance"], Low: ["Heavy rain looked unlikely", "Low chance"]};
    const m = map[hc.band];
    return {headline: m[0], sub: "What actually fell: " + d.actual.regional_mean_mm + " mm on average across the area, up to " + d.actual.highest_cell_mm + " mm in the wettest spot.",
      tint: hc.band, chip: m[1], tips: hc.band, label: hc.percent_label, aria: "Example day. Chance of heavy rain: " + hc.percent_label};
  }

  function renderGauge() {
    const r = state.replay;
    const v = r ? r.inputs.local_24h_mm : (state.fc && state.fc.inputs ? state.fc.inputs.average_forecast_24h_mm : null);
    $("rainWord").textContent = rainWord(v);
    $("gaugeFill").style.width = (num(v) === null ? 0 : clamp(num(v) / 65, 0, 1) * 100) + "%";
    $("rainMm").textContent = num(v) === null ? "No forecast available right now." : (r ? "Forecast for that day: " : "Average across Pune: ") + mm(v) + " mm";
  }

  function render() {
    const r = state.replay;
    $("banner").hidden = !r;
    if (r) $("bannerText").textContent = "Example from a past day: " + r.label;
    applyHero(r ? replayHero(r) : liveHero());
    const t = timeOnly(state.fc && state.fc.inputs && state.fc.inputs.fetched_at_local);
    $("updated").textContent = r ? "Past day. Nothing is sent." : (t ? "Updated " + t : "");
    $("areaCard").style.opacity = r ? 0.6 : 1;
    renderGauge(); renderReportBar(); drawReports(); renderObs(); renderPanel(); renderStormWatch();
  }

  function renderOfficial() {
    const wd = state.imd && state.imd.warning, nc = state.imd && state.imd.nowcast;
    const bits = [];
    const records = wd && Array.isArray(wd.records) ? wd.records : [];
    if (wd && wd.available && records.length) {
      const r = records[0];
      if (r.issue_age_assessment === "issued_within_24h" && r.issued_at_local) {
        const labels = (r.days || []).filter(d => d.warning_present).flatMap(d => (d.warnings || []).filter(w => w.code !== 1).map(w => "Day " + d.day_number + ": " + w.label));
        if (labels.length) bits.push("IMD district bulletin: " + labels.join(" · ") + " (issued " + dateTime(r.issued_at_local) + ").");
      }
    }
    const recs = nc && Array.isArray(nc.records) ? nc.records : [];
    if (nc && nc.available && recs.length) {
      const fresh = recs.filter(r => r.freshness === "recent_issue_time" && !r.expired_by_validity_time && r.issue_time_local);
      const labels = fresh.flatMap(r => (r.categories || []).filter(c => c.category_number !== 1).map(c => c.label));
      if (labels.length) bits.push("IMD nowcast: " + [...new Set(labels)].join(" · ") + ".");
    }
    const a = $("imdAlert");
    a.hidden = !bits.length; a.textContent = bits.join(" ");
  }

  function fillWards() {
    const sel = $("ward"), old = sel.value;
    sel.replaceChildren(new Option("Choose your area", ""));
    state.wards.slice().sort((a, b) => String(a.name).localeCompare(String(b.name))).forEach(w => sel.append(new Option(w.name, String(w.wardnum))));
    if ([...sel.options].some(o => o.value === old)) sel.value = old;
  }

  async function refresh() {
    const btn = $("refreshBtn"); btn.disabled = true; btn.textContent = "Refreshing...";
    try {
      const res = await Promise.allSettled([getJson("/prediction/forecast"), getJson("/ml/outlook"), getJson("/nowcast/imd/district-warning"), getJson("/nowcast/imd")]);
      state.fc = res[0].status === "fulfilled" ? res[0].value : null;
      state.ml = res[1].status === "fulfilled" ? res[1].value : null;
      state.imd = {warning: res[2].status === "fulfilled" ? res[2].value : {available: false}, nowcast: res[3].status === "fulfilled" ? res[3].value : {available: false}};
      state.wards = state.fc && Array.isArray(state.fc.wards) ? state.fc.wards : [];
      fillWards(); renderOfficial();
      if (!state.replay) loadMapScores();
      loadReports(); loadObservations(); loadStormWatch();
      if (!state.replay) render();
    } finally { btn.disabled = false; btn.textContent = "\u21BB Refresh"; }
  }

  async function loadEvents() {
    const sel = $("replaySel");
    try {
      const d = await getJson("/ml/replay/events");
      sel.replaceChildren();
      d.events.forEach(ev => sel.append(new Option(ev.label, ev.date)));
      $("replayGo").disabled = !d.events.length;
    } catch (e) { sel.replaceChildren(new Option("Examples are not available", "")); $("replayGo").disabled = true; }
  }

  async function startReplay() {
    const v = $("replaySel").value; if (!v) return;
    const btn = $("replayGo"); btn.disabled = true;
    try {
      state.replay = await getJson("/ml/replay?date=" + encodeURIComponent(v));
      render(); loadMapScores(v); window.scrollTo({top: 0, behavior: reduce ? "auto" : "smooth"});
    } catch (e) { $("subline").textContent = "The example is unavailable: " + (e.message || "error"); }
    finally { btn.disabled = false; }
  }

  function backToLive() { state.replay = null; render(); loadMapScores(); }

  const agoText = m => m < 1 ? "just now" : m < 60 ? m + " min ago" : Math.floor(m / 60) + " h ago";

  function ramp(t) {
    t = clamp(t, 0, 1);
    for (let i = 1; i < RAMP.length; i++) {
      if (t <= RAMP[i][0]) { const a = RAMP[i - 1], b = RAMP[i], u = (t - a[0]) / (b[0] - a[0]); return "rgb(" + a[1].map((c, j) => Math.round(c + (b[1][j] - c) * u)).join(",") + ")"; }
    }
    return "rgb(" + RAMP[RAMP.length - 1][1].join(",") + ")";
  }
  const polysOf = g => g.type === "Polygon" ? [g.coordinates] : g.coordinates;

  function buildProjection(wards) {
    let minx = 1e9, miny = 1e9, maxx = -1e9, maxy = -1e9;
    wards.forEach(w => polysOf(w.g).forEach(poly => poly.forEach(ring => ring.forEach(p => { minx = Math.min(minx, p[0]); maxx = Math.max(maxx, p[0]); miny = Math.min(miny, p[1]); maxy = Math.max(maxy, p[1]); }))));
    const cLon = (minx + maxx) / 2, cLat = (miny + maxy) / 2, kx = Math.cos(cLat * Math.PI / 180), pad = 34;
    const sc = Math.min((MAP.W - 2 * pad) / ((maxx - minx) * kx), (MAP.H - 2 * pad) / (maxy - miny));
    return (lon, lat) => [MAP.W / 2 + (lon - cLon) * kx * sc, MAP.H / 2 - (lat - cLat) * sc];
  }

  function ringPath(ring) { return "M" + ring.map(p => { const q = MAP.proj(p[0], p[1]); return q[0].toFixed(1) + " " + q[1].toFixed(1); }).join("L") + "Z"; }

  function buildMap() {
    const svg = $("mapSvg");
    svg.replaceChildren();
    const vp = document.createElementNS(NS, "g"); vp.id = "vp";
    const rg = document.createElementNS(NS, "g"); rg.id = "riversG";
    const wg = document.createElementNS(NS, "g"); wg.id = "wardsG";
    const hs = document.createElementNS(NS, "path"); hs.id = "hlSel";
    const hh = document.createElementNS(NS, "path"); hh.id = "hlHover";
    const lg = document.createElementNS(NS, "g"); lg.id = "labelsG";
    const mg = document.createElementNS(NS, "g"); mg.id = "meG";
    const rp = document.createElementNS(NS, "g"); rp.id = "repG";
    vp.append(rg, wg, hs, hh, lg, rp, mg); svg.append(vp);
    const wards = MAP.shape.wards;
    MAP.proj = buildProjection(wards);
    (MAP.shape.rivers || []).forEach(line => {
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", "M" + line.map(pt => { const q = MAP.proj(pt[0], pt[1]); return q[0].toFixed(1) + " " + q[1].toFixed(1); }).join("L"));
      rg.append(p);
    });
    MAP.paths.clear(); MAP.bbox.clear(); MAP.d.clear();
    wards.forEach((w, i) => {
      const polys = polysOf(w.g);
      const d = polys.map(poly => poly.map(ringPath).join("")).join("");
      MAP.d.set(String(w.id), d);
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", d); p.setAttribute("class", "w"); p.dataset.id = String(w.id);
      wg.append(p); MAP.paths.set(String(w.id), p);
      let big = polys[0], bigN = 0;
      polys.forEach(poly => { if (poly[0].length > bigN) { bigN = poly[0].length; big = poly; } });
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      big[0].forEach(pt => { const q = MAP.proj(pt[0], pt[1]); x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); });
      MAP.bbox.set(String(w.id), [x0, y0, x1, y1]);
      const t = document.createElementNS(NS, "text");
      t.setAttribute("x", ((x0 + x1) / 2).toFixed(1)); t.setAttribute("y", ((y0 + y1) / 2).toFixed(1)); t.dataset.id = String(w.id);
      lg.append(t);
    });
    const dot = document.createElementNS(NS, "circle"); dot.setAttribute("class", "mePulse"); dot.setAttribute("r", "6");
    const dot2 = document.createElementNS(NS, "circle"); dot2.setAttribute("class", "meDot"); dot2.setAttribute("r", "5");
    mg.append(dot, dot2); mg.style.display = "none";
    applyView(false);
  }

  function applyView(animate) {
    const vp = $("vp"); if (!vp) return;
    vp.style.transition = animate && !reduce ? "transform .7s cubic-bezier(.22,1,.36,1)" : "none";
    vp.style.transform = "translate(" + MAP.tx + "px," + MAP.ty + "px) scale(" + MAP.k + ")";
    $("labelsG").style.opacity = MAP.k >= 2.2 ? 1 : 0;
    const sx = MAP.W / Math.max($("mapSvg").getBoundingClientRect().width, 200), fs = 11.5 * sx / MAP.k;
    document.querySelectorAll("#labelsG text").forEach(t => { t.setAttribute("font-size", fs.toFixed(2)); t.setAttribute("stroke-width", (3 * sx / MAP.k).toFixed(2)); });
    document.querySelectorAll("#repG circle").forEach(c => c.setAttribute("r", String(Number(c.dataset.r) / MAP.k)));
    document.querySelectorAll("#meG circle").forEach(c => c.setAttribute("r", String((c.classList.contains("mePulse") ? 6 : 5) / MAP.k)));
    const touch = MAP.k > 1.02 ? "none" : "pan-y";
    $("mapSvg").style.touchAction = touch; $("mapBox").style.touchAction = touch;
  }

  function clampPan() { MAP.tx = clamp(MAP.tx, MAP.W - MAP.W * MAP.k, 0); MAP.ty = clamp(MAP.ty, MAP.H - MAP.H * MAP.k, 0); }

  function zoomAt(cx, cy, f, animate) {
    const nk = clamp(MAP.k * f, 1, 8), r = nk / MAP.k;
    MAP.tx = cx - (cx - MAP.tx) * r; MAP.ty = cy - (cy - MAP.ty) * r; MAP.k = nk; clampPan(); applyView(animate);
  }

  function fitView() { MAP.k = 1; MAP.tx = 0; MAP.ty = 0; applyView(true); }

  function toSvg(e) { const r = $("mapSvg").getBoundingClientRect(); return [(e.clientX - r.left) * MAP.W / r.width, (e.clientY - r.top) * MAP.H / r.height]; }

  function zoomToWard(id) {
    const b = MAP.bbox.get(String(id)); if (!b) return;
    const bw = Math.max(b[2] - b[0], 20), bh = Math.max(b[3] - b[1], 20);
    const k = clamp(0.5 * Math.min(MAP.W / bw, MAP.H / bh), 1.8, 6);
    MAP.k = k; MAP.tx = MAP.W / 2 - ((b[0] + b[2]) / 2) * k; MAP.ty = MAP.H / 2 - ((b[1] + b[3]) / 2) * k; clampPan(); applyView(true);
  }

  function pointInRing(x, y, ring) {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const xi = ring[i][0], yi = ring[i][1], xj = ring[j][0], yj = ring[j][1];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }

  function wardAt(lon, lat) {
    for (const w of MAP.shape.wards) for (const poly of polysOf(w.g)) { if (pointInRing(lon, lat, poly[0]) && !poly.slice(1).some(h => pointInRing(lon, lat, h))) return String(w.id); }
    return null;
  }

  function locateMe() {
    const panel = $("wardPanel");
    const say = text => { panel.replaceChildren(); const p = document.createElement("p"); p.className = "hint"; p.textContent = text; panel.append(p); };
    if (!MAP.shape) return say("The map is still loading. Try again in a moment.");
    if (!navigator.geolocation) return say("Your browser can't share location. Choose your area from the list instead.");
    say("Finding your location...");
    navigator.geolocation.getCurrentPosition(pos => {
      const lon = pos.coords.longitude, lat = pos.coords.latitude, id = wardAt(lon, lat);
      const q = MAP.proj(lon, lat), mg = $("meG");
      mg.style.display = ""; mg.querySelectorAll("circle").forEach(c => { c.setAttribute("cx", q[0].toFixed(1)); c.setAttribute("cy", q[1].toFixed(1)); });
      if (id) selectWard(id, {zoom: true, scroll: true}); else { selectWard(null); say("You seem to be outside Pune. You can still tap any area on the map."); }
    }, () => say("Location was not shared. Tap your area on the map or choose it from the list."), {enableHighAccuracy: false, timeout: 10000, maximumAge: 300000});
  }

  function ensureShape() {
    if (MAP.shape) return Promise.resolve(true);
    if (!MAP.promise) {
      MAP.promise = getJson("/ml/map/shape").then(d => { MAP.shape = d; buildMap(); recolor(); updateSel(); $("mapMsg").hidden = true; return true; })
        .catch(e => { MAP.promise = null; $("mapMsg").hidden = false; $("mapMsg").textContent = "Map unavailable: " + (e.message || "could not load ward shapes"); return false; });
    }
    return MAP.promise;
  }

  async function loadMapScores(date) {
    const ok = await ensureShape(); if (!ok) return;
    try {
      const d = await getJson("/ml/map/scores" + (date ? "?date=" + encodeURIComponent(date) : ""));
      MAP.scores = d.scores; MAP.replay = !!d.replay; MAP.note = d.note || "";
      const tag = $("mapTag"); tag.hidden = !MAP.replay; if (MAP.replay && state.replay) tag.textContent = "Replay · " + (state.replay.date ? new Date(state.replay.date + "T00:00:00").toLocaleDateString("en-IN", {day: "numeric", month: "short", year: "numeric"}) : "past day");
      setMapNote(); recolor(); renderPanel();
    } catch (e) {
      if (!MAP.scores) { $("mapMsg").hidden = false; $("mapMsg").textContent = "Risk colours unavailable: " + (e.message || "error"); }
    }
  }

  function drawReports() {
    const g = $("repG"); if (!g) return;
    g.replaceChildren();
    if (state.replay) return;
    Object.keys(REP.wards).forEach(id => {
      const b = MAP.bbox.get(id); if (!b) return;
      const w = REP.wards[id], cx = ((b[0] + b[2]) / 2).toFixed(1), cy = ((b[1] + b[3]) / 2).toFixed(1), col = REP_COLORS[w.max_severity] || REP_COLORS[1], r = 15 + Math.min(w.count, 5) * 2;
      if (w.minutes_ago <= 30) { const ring = document.createElementNS(NS, "circle"); ring.setAttribute("class", "ring"); ring.setAttribute("cx", cx); ring.setAttribute("cy", cy); ring.setAttribute("stroke", col); ring.dataset.r = String(r); g.append(ring); }
      const pin = document.createElementNS(NS, "circle"); pin.setAttribute("class", "pin"); pin.setAttribute("cx", cx); pin.setAttribute("cy", cy); pin.setAttribute("fill", col); pin.setAttribute("fill-opacity", w.people > 1 ? "1" : "0.78"); pin.dataset.r = String(r); g.append(pin);
    });
    Object.keys(REP.rain).forEach(id => {
      const b = MAP.bbox.get(id); if (!b) return;
      const w = REP.rain[id], cx = (b[0] + (b[2] - b[0]) * 0.3).toFixed(1), cy = (b[1] + (b[3] - b[1]) * 0.3).toFixed(1), r = 9 + w.max_intensity * 3;
      if (w.minutes_ago <= 20) { const ring = document.createElementNS(NS, "circle"); ring.setAttribute("class", "ring"); ring.setAttribute("cx", cx); ring.setAttribute("cy", cy); ring.setAttribute("stroke", "#4aa3ff"); ring.dataset.r = String(r); g.append(ring); }
      const pin = document.createElementNS(NS, "circle"); pin.setAttribute("class", "pin"); pin.setAttribute("cx", cx); pin.setAttribute("cy", cy); pin.setAttribute("fill", "#4aa3ff"); pin.setAttribute("fill-opacity", w.people > 1 ? "1" : "0.78"); pin.dataset.r = String(r); g.append(pin);
    });
    applyView(false);
  }

  async function loadReports() {
    try {
      const d = await getJson("/ml/reports");
      REP.wards = d.wards || {}; REP.total = d.total || 0; REP.bot = d.bot || null; REP.rain = d.rain || {}; REP.rainTotal = d.rain_total || 0; REP.rainRecent = d.rain_recent || {people: 0, wards: 0};
    } catch (e) { REP.wards = {}; REP.total = 0; REP.rain = {}; REP.rainTotal = 0; REP.rainRecent = {people: 0, wards: 0}; }
    renderReportBar(); drawReports(); if (MAP.sel) renderPanel(); if (!state.replay) render();
  }


  async function loadObservations() {
    try { const d = await getJson("/ml/observations"); OBS.stations = d.stations || []; OBS.source = d.source || ""; } catch (e) { OBS.stations = []; OBS.source = ""; }
    renderObs(); if (!state.replay) render();
  }

  function updateSel() {
    const hs = $("hlSel"); if (!hs) return;
    hs.setAttribute("d", MAP.sel && MAP.d.has(MAP.sel) ? MAP.d.get(MAP.sel) : "");
  }

  function setupMap() {
    const svg = $("mapSvg"), box = $("mapBox");
    document.querySelectorAll(".seg button").forEach(b => b.addEventListener("click", () => {
      MAP.mode = b.dataset.mode; document.querySelectorAll(".seg button").forEach(x => x.classList.toggle("on", x === b)); setMapNote(); recolor();
    }));
    $("zIn").addEventListener("click", () => zoomAt(MAP.W / 2, MAP.H / 2, 1.6, true));
    $("zOut").addEventListener("click", () => zoomAt(MAP.W / 2, MAP.H / 2, 1 / 1.6, true));
    $("zFit").addEventListener("click", fitView);
    $("locate").addEventListener("click", locateMe);
    svg.addEventListener("wheel", e => { if (!(e.ctrlKey || e.metaKey)) return; e.preventDefault(); const c = toSvg(e); zoomAt(c[0], c[1], e.deltaY < 0 ? 1.18 : 1 / 1.18, false); }, {passive: false});
    svg.addEventListener("dblclick", e => { const c = toSvg(e); zoomAt(c[0], c[1], 1.8, true); });
    const ptrs = new Map(); let last = null, pinch = null;
    svg.addEventListener("pointerdown", e => {
      ptrs.set(e.pointerId, [e.clientX, e.clientY]); MAP.moved = false; last = [e.clientX, e.clientY];
      if (ptrs.size === 2) { const a = [...ptrs.values()]; pinch = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]); }
    });
    window.addEventListener("pointermove", e => {
      if (!ptrs.has(e.pointerId)) return;
      ptrs.set(e.pointerId, [e.clientX, e.clientY]);
      if (ptrs.size === 2 && pinch) {
        const a = [...ptrs.values()], d = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]);
        const r = svg.getBoundingClientRect(), cx = ((a[0][0] + a[1][0]) / 2 - r.left) * MAP.W / r.width, cy = ((a[0][1] + a[1][1]) / 2 - r.top) * MAP.H / r.height;
        zoomAt(cx, cy, d / pinch, false); pinch = d; MAP.moved = true; return;
      }
      if (ptrs.size === 1 && last) {
        const dx = e.clientX - last[0], dy = e.clientY - last[1];
        if (Math.abs(dx) + Math.abs(dy) > 3) MAP.moved = true;
        if (MAP.moved && MAP.k > 1.02) {
          const r = svg.getBoundingClientRect();
          MAP.tx += dx * MAP.W / r.width; MAP.ty += dy * MAP.H / r.height; clampPan(); applyView(false); $("mapTip").hidden = true;
        }
        last = [e.clientX, e.clientY];
      }
    });
    const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; if (ptrs.size === 0) last = null; };
    window.addEventListener("pointerup", up); window.addEventListener("pointercancel", up);
    svg.addEventListener("pointermove", e => {
      if (e.pointerType !== "mouse" || ptrs.size) return;
      const p = e.target.closest ? e.target.closest("path.w") : null;
      const hh = $("hlHover"); if (!hh) return;
      if (p) { hh.setAttribute("d", MAP.d.get(p.dataset.id) || ""); showTip(e, p.dataset.id); } else { hh.setAttribute("d", ""); $("mapTip").hidden = true; }
    });
    svg.addEventListener("pointerleave", () => { const hh = $("hlHover"); if (hh) hh.setAttribute("d", ""); $("mapTip").hidden = true; });
    svg.addEventListener("click", e => {
      if (MAP.moved) { MAP.moved = false; return; }
      const p = e.target.closest ? e.target.closest("path.w") : null;
      if (p) selectWard(p.dataset.id, {zoom: MAP.k < 1.6}); else if (MAP.sel) selectWard(null);
    });
    ensureShape();
  }



  function toggleLegend() { const p = $("legPop"); const open = p.hidden; p.hidden = !open; $("legToggle").setAttribute("aria-expanded", String(open)); }

  function recolor() {
    if (!MAP.shape) return;
    const learned = MAP.mode === "learned", sc = MAP.scores || {};
    MAP.paths.forEach((p, id) => {
      const r = sc[id]; const raw = r ? (learned ? r.li : r.s) : null;
      p.style.fill = raw === null || raw === undefined ? "#22313b" : ramp(raw);
    });
    $("legCap").textContent = learned ? "How often flooding is reported" : (MAP.replay ? "Risk on that day" : "Risk today");
    $("legLow").textContent = learned ? "Rarely" : "Lower"; $("legHigh").textContent = learned ? "Often" : "Higher";
    document.querySelectorAll("#labelsG text").forEach(t => { const r = sc[t.dataset.id]; const n = r ? r.n : ""; t.textContent = n.length > 18 ? n.slice(0, 17) + "…" : n; });
  }

  function renderPanel() {
    const panel = $("wardPanel"), id = MAP.sel, r = id && MAP.scores ? MAP.scores[id] : null;
    panel.replaceChildren();
    if (!r) { panel.append(el("p", "Choose an area above, or tap one on the map, to see details.", "hint")); return; }
    panel.append(el("h3", r.n)); panel.lastChild.style.marginTop = "14px";
    const dl = el("dl", undefined, "facts"); dl.style.borderTop = "0"; dl.style.marginTop = "4px"; dl.style.paddingTop = "0";
    const add = (k, v) => { dl.append(el("dt", k), el("dd", v)); };
    add(MAP.replay ? "Risk on that day" : "Risk today", levelWord(r.l, r.s));
    add("Rain expected, next 24 hours", r.f24 === null || r.f24 === undefined ? "-" : rainWord(r.f24) + " (" + r.f24.toFixed(1) + " mm)");
    add("Past flood reports", proneWord(r.li));
    const rpt = REP.wards[id], rn = REP.rain[id];
    if (!state.replay && (rpt || rn)) {
      const n = (rpt ? rpt.count : 0) + (rn ? rn.count : 0);
      add("Resident reports (last few hours)", n + (n === 1 ? " report" : " reports"));
    }
    panel.append(dl);
  }

  function selectWard(id, opts) {
    opts = opts || {};
    MAP.sel = id === null || id === undefined || id === "" ? null : String(id);
    updateSel(); renderPanel();
    const sel = $("ward");
    if (MAP.sel !== null && sel.value !== MAP.sel && [...sel.options].some(o => o.value === MAP.sel)) sel.value = MAP.sel;
    if (MAP.sel === null && sel.value) sel.value = "";
    if (opts.zoom && MAP.sel !== null) { zoomToWard(MAP.sel); if (opts.scroll) $("mapCard").scrollIntoView({behavior: reduce ? "auto" : "smooth", block: "nearest"}); }
    else if (opts.zoom) fitView();
  }
  function mapSelectFromSelect() { selectWard($("ward").value || null, {zoom: true, scroll: true}); }

  function showTip(e, id) {
    const tip = $("mapTip"), r = MAP.scores && MAP.scores[id];
    if (!r) { tip.hidden = true; return; }
    tip.replaceChildren(el("b", r.n), el("span", MAP.mode === "learned" ? proneWord(r.li) : (MAP.replay ? "Risk then: " : "Risk today: ") + levelWord(r.l, r.s)));
    tip.hidden = false;
    const box = $("mapBox").getBoundingClientRect();
    let x = e.clientX - box.left + 14, y = e.clientY - box.top + 14;
    if (x + 200 > box.width) x = e.clientX - box.left - 210;
    if (y + 60 > box.height) y = e.clientY - box.top - 60;
    tip.style.left = Math.max(6, x) + "px"; tip.style.top = Math.max(6, y) + "px";
  }

  function renderReportBar() {
    const n = REP.total, m = REP.rainTotal;
    $("repText").textContent = state.replay ? "Resident reports are hidden in examples."
      : (n + m) === 0 ? "No resident reports right now."
      : (n ? n + (n === 1 ? " flood report" : " flood reports") : "") + (n && m ? " and " : "") + (m ? m + (m === 1 ? " rain report" : " rain reports") : "") + " from residents (unverified).";
    const a = $("repLink");
    if (REP.bot && REP.bot.link) { a.href = REP.bot.link; a.hidden = false; } else a.hidden = true;
  }

  function renderObs() {
    const card = $("obsCard"), list = OBS.stations;
    if (!list.length || state.replay) { card.hidden = true; return; }
    card.hidden = false;
    $("obsRows").replaceChildren(...list.flatMap(s => [el("dt", s.station), el("dd", s.mm.toFixed(1) + " mm")]));
    const newest = list.reduce((m, s) => Math.min(m, s.minutes_ago), 1e9);
    $("obsNote").textContent = "Rain recorded over the last 24 hours. " + (OBS.source || "IMD station data") + ", updated " + agoText(newest) + ".";
  }

  function setMapNote() {
    $("mapNote").textContent = MAP.mode === "learned"
      ? "Colours show where waterlogging has often been reported in the news since 2022. Not an official flood map."
      : "Colours show today's expected waterlogging risk by area. Not an official flood map.";
  }

  async function toggleLoop() {
    const img = $("swImg"), btn = $("swLoopBtn"), note = $("swLoopNote");
    if (img.dataset.mode === "loop") { img.dataset.mode = "map"; img.src = "/storm/map?" + Date.now(); btn.textContent = "\u25B6 Play 3-hour loop"; note.textContent = ""; return; }
    note.textContent = "Loading...";
    try {
      const s = await getJson("/storm/loop/status");
      if (s.frames < 4) { note.textContent = "The loop is still being prepared. Try again in a few minutes."; return; }
      img.dataset.mode = "loop"; img.src = "/storm/loop?" + Date.now(); btn.textContent = "\u25A0 Show latest image";
      note.textContent = "The last 3 hours, one picture every 10 minutes.";
    } catch (e) { note.textContent = "The loop is unavailable right now."; }
  }

  async function loadStormWatch() {
    try {
      const d = await getJson("/storm/watch");
      SW.available = !!d.available; SW.level = d.level || "CLEAR"; SW.slot = d.slot_ist || "";
    } catch (e) { SW.available = false; SW.level = "CLEAR"; }
    fetch("/storm/loop/status").catch(() => {});
    renderStormWatch();
    if (!state.replay) render();
  }

  function renderStormWatch() {
    $("swCard").hidden = !!state.replay;
    if (state.replay) return;
    const img = $("swImg");
    if (!SW.available) { $("swTitle").textContent = "The satellite view is still loading."; img.style.display = "none"; $("swNote").textContent = ""; return; }
    $("swTitle").textContent = SW.level === "CLEAR" ? "No storm clouds near Pune right now." : "Very cold storm clouds are nearby. Clouds do not always mean rain.";
    img.style.display = "block"; img.style.cursor = "zoom-in"; img.onclick = () => window.open("/storm/map", "_blank");
    if (img.dataset.mode !== "loop" && !img.dataset.loaded) { img.src = "/storm/map?" + Date.now(); img.dataset.loaded = "1"; }
    $("swNote").textContent = (SW.slot ? "Updated " + SW.slot.replace(/^\d{4}-\d{2}-\d{2} /, "") + ". " : "") + "Himawari-9 satellite. This shows clouds, not rain.";
  }

  function init() {
    document.querySelectorAll(".seg button").forEach(b => b.addEventListener("click", () => {
      MAP.mode = b.dataset.mode; document.querySelectorAll(".seg button").forEach(x => x.classList.toggle("on", x === b)); setMapNote(); recolor();
    }));
    $("refreshBtn").addEventListener("click", () => refresh().catch(() => {}));
    $("ward").addEventListener("change", mapSelectFromSelect);
    $("locate2").addEventListener("click", locateMe);
    $("replayGo").addEventListener("click", startReplay);
    $("bannerBack").addEventListener("click", backToLive);
    $("swLoopBtn").addEventListener("click", toggleLoop);
    $("legToggle").addEventListener("click", toggleLegend);
    setInterval(() => { if (!state.replay && !document.hidden) refresh().catch(() => {}); }, 600000);
    setInterval(() => { if (!state.replay && !document.hidden) loadStormWatch(); }, 600000);
    setInterval(() => { if (!state.replay && !document.hidden) loadReports(); }, 60000);
    setupMap(); setMapNote(); loadEvents(); render(); loadStormWatch();
    refresh().catch(() => { render(); });
  }
  init();

})();
</script>
</body>
</html>

"""
