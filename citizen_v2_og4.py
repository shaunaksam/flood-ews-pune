PAGE_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>Pune Rainwatch</title>
<style>
:root{--bg:#F3F0E7;--card:#FFFEFA;--ink:#24312a;--muted:#6b6355;--line:#e1dac8;--accent:#315E50;--btnink:#FFFEFA;--low:#315E50;--watch:#C28B43;--high:#B65348;--nodata:#e6e1d2;--meterbg:#e6e1d2}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:640px;margin:0 auto;padding:10px 14px 36px}
.top{padding:10px 2px 4px}
.brand{font-weight:700;font-size:1.05rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:14px 0}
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
.lang-btn{min-height:30px;padding:0 8px;font-size:.82rem;border-color:transparent;color:var(--muted)}
.lang-btn.on{color:var(--accent);border-color:var(--accent)}
.gauge{height:12px;border-radius:6px;background:var(--meterbg);margin:10px 0 4px;overflow:hidden}
.gauge i{display:block;height:100%;width:0;background:var(--accent);border-radius:6px}
.scale span:nth-child(2){margin-left:8%}
.big{font-size:1.3rem;font-weight:700;margin:0}
.tips{margin:0;padding-left:1.2rem}
.tips li{margin:6px 0}
.banner{display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--accent);color:var(--btnink);border-radius:9px;padding:10px 14px;margin:10px 0;font-weight:600;flex-wrap:nowrap}
.banner span{min-width:0;flex:1 1 auto}
.banner[hidden]{display:none}
.banner .btn{background:var(--btnink);color:var(--accent);border-color:var(--btnink);min-height:36px;white-space:nowrap;flex:0 0 auto;padding:0 12px;font-size:.9rem}
.seg{display:inline-flex;background:var(--meterbg);border-radius:10px;padding:3px;margin-bottom:12px}
.seg button{border:0;background:transparent;color:var(--ink);font:inherit;font-size:.95rem;padding:8px 14px;border-radius:8px;cursor:pointer}
.seg button.on{background:var(--card);font-weight:700;box-shadow:0 1px 2px rgba(0,0,0,.18)}
.mapbox{position:relative;background:#5b6b63;border-radius:9px;overflow:hidden}
#mapSvg{display:block;width:100%;height:auto;aspect-ratio:1000/860;user-select:none}
.w{stroke:#44524b;stroke-width:.8;cursor:pointer}
#hlSel{fill:none;stroke:#fff;stroke-width:2.6;pointer-events:none}
#hlHover{fill:rgba(255,255,255,.14);stroke:#fff;stroke-width:1.2;pointer-events:none}
#riversG path{fill:none;stroke:#4aa3ff;stroke-opacity:.5;stroke-width:1.4;pointer-events:none}
#labelsG{pointer-events:none}
#labelsG text{fill:#fff;text-anchor:middle;paint-order:stroke;stroke:#2a332e;dominant-baseline:middle}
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
.visually-hidden{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
</style>
</head>
<body data-band="none">
<div class="wrap">
  <header class="top" style="display:flex;justify-content:space-between;align-items:center">
    <span class="brand">Pune Rainwatch</span>
    <span id="langToggle" role="group" aria-label="Language">
      <button type="button" class="btn small lang-btn on" id="langEn" data-lang="en">English</button>
      <span class="muted" aria-hidden="true">|</span>
      <button type="button" class="btn small lang-btn" id="langMr" data-lang="mr">मराठी</button>
    </span>
  </header>

  <div class="banner" id="banner" hidden><span id="bannerText"></span><button class="btn" id="bannerBack" type="button">Back</button></div>

  <section class="card" id="heroCard" aria-live="polite">
    <h1 data-i18n="hero.h1">How's the rain looking in Pune?</h1>
    <p class="pill" id="pill"><i></i><span id="pillText">Checking...</span></p>
    <h2 id="headline" style="margin-top:10px">Checking the forecast...</h2>
    <p class="sub" id="subline"></p>
    <div class="meter" id="meter" role="img" aria-label="Chance of heavy rain"><span></span><span></span><span></span></div>
    <div class="meterLabels"><span data-i18n="scale.low">Low</span><span data-i18n="scale.medium">Medium</span><span data-i18n="scale.high">High</span></div>
    <p class="chance" id="chance"></p>
    <div class="card" id="rainCard" style="margin:14px 0 0;background:var(--meterbg);border:0">
      <p class="small muted" data-i18n="rain.title" style="margin-bottom:6px">Expected rainfall, next 24 hours</p>
      <p class="big" id="rainWord">--</p>
      <div class="gauge" aria-hidden="true"><i id="gaugeFill"></i></div>
      <div class="scale" aria-hidden="true"><span data-i18n="scale.none">None</span><span data-i18n="scale.light">Light</span><span data-i18n="scale.heavy">Heavy</span></div>
      <p class="small" id="rainMm">Average across Pune.</p>
    </div>
    <div class="updRow"><span id="updated"></span><button class="btn" id="refreshBtn" type="button">&#8635; <span id="refreshLabel" data-i18n="btn.refresh">Refresh</span></button></div>
  </section>

  <section class="card" id="obsCard" hidden>
    <h2 data-i18n="obs.title">Rain recorded</h2>
    <dl class="facts" id="obsRows"></dl>
    <p class="small" id="obsNote"></p>
  </section>

  <section class="card">
    <h2 data-i18n="tips.title">What should I do?</h2>
    <ul class="tips" id="tips"></ul>
  </section>

  <section class="card" id="areaCard">
    <h2 data-i18n="area.title">Find your area</h2>
    <div class="row">
      <input type="text" id="areaSearch" list="areaSearchList" placeholder="Find your area in Pune..." data-i18n-ph="search.placeholder" autocomplete="off">
      <datalist id="areaSearchList"></datalist>
      <select id="ward" aria-label="Choose your area" data-i18n-aria="area.selectAria" class="visually-hidden"><option value="" data-i18n="area.choose">Choose your area</option></select>
      <button class="btn" id="locate2" type="button" data-i18n="area.useLocation">Use my location</button>
    </div>
    <div id="wardPanel"></div>
  </section>

  <section class="card" id="mapCard">
    <h2 data-i18n="map.title">Pune map</h2>
    <div class="seg" role="group" aria-label="Map view">
      <button type="button" class="on" data-mode="now" data-i18n="map.tab.now">Today's risk</button>
      <button type="button" data-mode="learned" data-i18n="map.tab.learned">Areas with higher susceptibility</button>
    </div>
    <div class="mapbox" id="mapBox">
      <svg id="mapSvg" viewBox="0 0 1000 860" role="img" aria-label="Map of Pune areas"></svg>
      <div class="mapmsg" id="mapMsg" data-i18n="map.loading">Loading map...</div>
      <span class="maptag" id="mapTag" hidden data-i18n="map.example">Example</span>
      <div class="mctl">
        <button type="button" id="zIn" aria-label="Zoom in">+</button>
        <button type="button" id="zOut" aria-label="Zoom out">&minus;</button>
        <button type="button" id="zFit" aria-label="Show the whole city">&#10530;</button>
      </div>
      <button type="button" class="legend" id="legToggle" aria-expanded="false"><span id="legCap">Risk today</span> <span aria-hidden="true">ⓘ</span></button>
      <div class="legPop" id="legPop" hidden><div class="legbar"></div><div class="legrow"><span id="legLow">Lower</span><span id="legHigh">Higher</span></div></div>
      <div class="tip" id="mapTip" hidden></div>
    </div>
    <div class="mapfoot">
      <span class="small" id="repText">No resident reports right now.</span>
      <a class="btn small" id="repLink" href="#" target="_blank" rel="noopener" hidden data-i18n="map.report">Report rain or flooding on Telegram</a>
    </div>
    <p class="small" id="mapNote" style="margin-top:10px"></p>
  </section>

  <section class="card sat" id="swCard">
    <button type="button" id="swToggle" aria-expanded="false" style="all:unset;display:flex;width:100%;justify-content:space-between;align-items:center;cursor:pointer">
      <h2 data-i18n="sat.title" style="margin:0">Satellite cloud watch</h2>
      <span aria-hidden="true" id="swChevron">&#9662;</span>
    </button>
    <p id="swTitle" class="small muted" style="margin-top:8px">Loading...</p>
    <div id="swBody" hidden>
      <img id="swImg" src="/storm/map" alt="Satellite image of clouds over Pune and the Western Ghats" style="display:none" loading="lazy">
      <button type="button" class="btn small" id="swLoopBtn">&#9654; <span data-i18n="sat.playLoop">Play 3-hour loop</span></button>
      <p class="small" id="swLoopNote" style="margin-top:8px"></p>
      <p class="small" id="swCaptureTime"></p>
      <p class="small" id="swNote"></p>
    </div>
  </section>

  <section class="card">
    <details id="how">
      <summary data-i18n="how.title">How it works</summary>
      <ol id="howList">
        <li data-i18n="how.1">We read rain forecasts from several weather models and average them.</li>
        <li data-i18n="how.2">We compare them with Pune's real rain records to estimate the chance of heavy rain.</li>
        <li data-i18n="how.3">The map shows today's risk and the areas where waterlogging has often been reported.</li>
        <li data-i18n="how.4">Residents' reports on Telegram add what forecasts can miss.</li>
        <li data-i18n="how.5">Rainfall figures near Khadakwasla and upstream catchments come from forecast rainfall, not live dam-discharge telemetry, unless stated otherwise.</li>
      </ol>
      <p class="small" data-i18n="how.disclaimer">This is a student prototype. It estimates rain, not floods. Not an official warning.</p>
      <div class="example">
        <p><b data-i18n="how.example.title">See an example</b></p>
        <p class="small" data-i18n="how.example.sub">Replay a real past day to see what this page would have shown. Nothing is sent to anyone.</p>
        <div class="row"><select id="replaySel" aria-label="Choose a past day" data-i18n-aria="how.example.selectAria"></select><button class="btn" id="replayGo" type="button" data-i18n="how.example.btn">Show example</button></div>
      </div>
    </details>
  </section>

  <section class="card" id="officialCard">
    <h2 data-i18n="official.title">Official information</h2>
    <p data-i18n="official.body">For official forecasts and warnings, refer to the India Meteorological Department (IMD).</p>
    <div class="alertline" id="imdAlert" hidden></div>
    <a class="btn" href="https://mausam.imd.gov.in/" target="_blank" rel="noopener" data-i18n="official.open">Open IMD</a>
  </section>

  <p class="foot"><span data-i18n="footer.notOfficial">Not an official warning.</span> <a href="/about" data-i18n="footer.about">About, data sources and privacy</a></p>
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

  const I18N = {
    en: {
      "hero.h1": "How's the rain looking in Pune?",
      "scale.low": "Low", "scale.medium": "Medium", "scale.high": "High",
      "scale.none": "None", "scale.light": "Light", "scale.heavy": "Heavy",
      "rain.title": "Expected rainfall, next 24 hours", "btn.refresh": "Refresh", "btn.refreshing": "Refreshing...",
      "search.placeholder": "Find your area in Pune...",
      "map.title": "Pune map", "map.tab.now": "Today's risk", "map.tab.learned": "Areas with higher susceptibility",
      "map.example": "Example", "map.report": "Report rain or flooding on Telegram", "map.loading": "Loading map...",
      "map.note.now": "Colours show today's expected waterlogging risk by area. Susceptibility shown here does not mean flooding is currently happening. Not an official flood map.",
      "map.note.learned": "Colours show where waterlogging has often been reported in the news since 2022. This is a past-reports pattern, not a live or confirmed flood map.",
      "legend.now": "Risk today", "legend.replay": "Risk on that day", "legend.learned": "How often flooding is reported",
      "legend.lower": "Lower", "legend.higher": "Higher", "legend.rarely": "Rarely", "legend.often": "Often",
      "area.title": "Find your area", "area.choose": "Choose your area", "area.selectAria": "Choose your area",
      "area.useLocation": "Use my location", "area.hint": "Choose an area above, or tap one on the map, to see details.",
      "area.riskToday": "Today's risk", "area.riskThatDay": "Risk on that day", "area.rainNext24": "Rain expected, next 24 hours",
      "area.pastReports": "Past flood reports", "area.residentReports": "Resident reports (last few hours)",
      "area.report1": "report", "area.reportMany": "reports",
      "level.low": "Low", "level.medium": "Medium", "level.high": "High", "level.unknown": "Unknown",
      "prone.unknown": "Not known", "prone.often": "Often reported", "prone.sometimes": "Sometimes reported", "prone.rarely": "Rarely reported",
      "rainword.none": "No estimate", "rainword.noRain": "No rain expected", "rainword.veryLight": "Very light rain",
      "rainword.light": "Light rain", "rainword.moderate": "Moderate rain", "rainword.heavy": "Heavy rain",
      "gauge.noForecast": "No forecast available right now.", "gauge.forecastForDay": "Forecast for that day:", "gauge.average": "Average across Pune:",
      "ago.now": "just now", "ago.min": "min ago", "ago.hour": "h ago",
      "banner.example": "Example from a past day:", "updated.pastDay": "Past day. Nothing is sent.", "updated.prefix": "Updated",
      "obs.title": "Rain recorded", "obs.note": "Rain recorded over the last 24 hours.", "obs.defaultSource": "IMD station data", "obs.updated": "updated",
      "tips.title": "What should I do?",
      "tips.dry.1": "Nothing special needed today.", "tips.dry.2": "Rain can still surprise you. Check back if the sky darkens.",
      "tips.low.1": "Light rain is possible. Keep an umbrella handy.", "tips.low.2": "Heavy rain looks unlikely, but check back later in the day.",
      "tips.watch.1": "Carry rain gear and allow extra travel time.", "tips.watch.2": "Avoid known waterlogging spots and low underpasses.",
      "tips.high.1": "Avoid underpasses, low-lying roads and riverside paths.", "tips.high.2": "Delay non-essential travel, especially during heavy rain.",
      "tips.none.1": "No estimate is available right now.", "tips.none.2": "Check official IMD updates before travelling.",
      "tips.floodwater": "Never walk or drive through floodwater.",
      "rep.hiddenInExample": "Resident reports are hidden in examples.", "rep.none": "No resident reports right now.",
      "rep.flood1": "flood report", "rep.floodMany": "flood reports", "rep.and": "and", "rep.rain1": "rain report", "rep.rainMany": "rain reports",
      "rep.fromResidents": "from residents (unverified).",
      "sat.title": "Satellite cloud watch", "sat.playLoop": "Play 3-hour loop",
      "sat.unavailable": "The satellite view is unavailable right now.",
      "sat.noColdCloud": "No very cold cloud tops detected over Pune in the latest image.",
      "sat.coldCloudNearby": "Very cold cloud tops are visible nearby in the latest image. This shows cloud-top temperature, not confirmed rainfall.",
      "sat.captured": "Image captured",
      "sat.note": "Satellite infrared imagery shows cloud-top temperature and cloud patterns, not confirmed rainfall.",
      "loop.loading": "Loading...", "loop.preparing": "The loop is still being prepared. Try again in a few minutes.",
      "loop.showLatest": "Show latest image", "loop.last3h": "The last 3 hours, one picture every 10 minutes.", "loop.unavailable": "The loop is unavailable right now.",
      "how.title": "How it works",
      "how.1": "We read rain forecasts from several weather models and average them.",
      "how.2": "We compare them with Pune's real rain records to estimate the chance of heavy rain.",
      "how.3": "The map shows today's risk and the areas where waterlogging has often been reported.",
      "how.4": "Residents' reports on Telegram add what forecasts can miss.",
      "how.5": "Rainfall figures near Khadakwasla and upstream catchments come from forecast rainfall, not live dam-discharge telemetry, unless stated otherwise.",
      "how.disclaimer": "This is a student prototype. It estimates rain, not floods. Not an official warning.",
      "how.example.title": "See an example", "how.example.sub": "Replay a real past day to see what this page would have shown. Nothing is sent to anyone.",
      "how.example.btn": "Show example", "how.example.selectAria": "Choose a past day",
      "official.title": "Official information", "official.body": "For official forecasts and warnings, refer to the India Meteorological Department (IMD).",
      "official.open": "Open IMD", "official.day": "Day", "official.districtBulletin": "IMD district bulletin", "official.issued": "issued", "official.nowcast": "IMD nowcast",
      "footer.about": "About, data sources and privacy", "footer.notOfficial": "Not an official warning.",
      "search.noMatch": "No area matches that search.", "lang.name": "English",
      "locate.mapLoading": "The map is still loading. Try again in a moment.",
      "locate.noGeolocation": "Your browser can't share location. Choose your area from the list instead.",
      "locate.finding": "Finding your location...",
      "locate.outsidePune": "You seem to be outside Pune. You can still tap any area on the map.",
      "locate.notShared": "Location was not shared. Tap your area on the map or choose it from the list.",
      "hero.watchHeadline": "Rain watch in effect", "hero.watchSub": "Forecast rain is heavy enough in parts of Pune or its dam catchments to be worth watching. This is not an official warning.",
      "hero.highHeadline": "Heavy rain is likely", "hero.highSub": "Plan travel carefully and avoid low-lying roads today.",
      "hero.watchBandHeadline": "Rain is on the way", "hero.watchBandSub": "A good day to carry rain gear and allow extra travel time.",
      "hero.dryHeadline": "A dry day ahead", "hero.lightPossible": "Light rain possible", "hero.lowSub": "Heavy rain looks unlikely across Pune in the next 24 hours.",
      "hero.unavailableHeadline": "Outlook unavailable", "hero.unavailableSub": "No estimate right now. Please check official IMD updates.",
      "hero.heavyFallenHeadline": "Heavy rain has fallen", "hero.fallenHeadline": "Rain has fallen",
      "hero.recorded": "recorded", "hero.mmLast24h": "mm in the last 24 hours.",
      "hero.waterloggingExpected": "Expect waterlogging and slow traffic.", "hero.roadsWet": "Roads may be wet in places.",
      "hero.residentsReport": "Residents report heavy rain", "hero.residentsIn": "residents in", "hero.areasReport": "areas report steady or heavy rain in the last 90 minutes. Not yet confirmed.",
      "hero.satelliteNote": "The satellite view below shows storm clouds nearby, which do not always mean rain.",
      "hero.replayHighHeadline": "Heavy rain was likely", "hero.replayWatchHeadline": "Rain was likely", "hero.replayLowHeadline": "Heavy rain looked unlikely",
      "hero.replayWhatFell": "What actually fell:", "hero.replayAverage": "mm on average across the area", "hero.replayUpTo": "up to", "hero.replayWettest": "mm in the wettest spot.",
      "chip.rainWatch": "Rain watch", "chip.highChance": "High chance", "chip.moderateChance": "Moderate chance", "chip.lowChance": "Low chance",
      "chip.noEstimate": "No estimate", "chip.heavyRecorded": "Heavy rain recorded", "chip.rainRecorded": "Rain recorded", "chip.residentReports": "Resident reports",
      "aria.chanceOfHeavyRain": "Chance of heavy rain in the next 24 hours:", "aria.noEstimate": "no estimate", "aria.exampleDay": "Example day. Chance of heavy rain:"
    },
    mr: {
      "hero.h1": "\u092a\u0941\u0923\u094d\u092f\u093e\u0924 \u092a\u093e\u0935\u0938\u093e\u091a\u0940 \u0938\u094d\u0925\u093f\u0924\u0940 \u0915\u093e\u092f \u0906\u0939\u0947?",
      "scale.low": "\u0915\u092e\u0940", "scale.medium": "\u092e\u0927\u094d\u092f\u092e", "scale.high": "\u091c\u093e\u0938\u094d\u0924",
      "scale.none": "\u0928\u093e\u0939\u0940", "scale.light": "\u0939\u0932\u0915\u0940", "scale.heavy": "\u091c\u094b\u0930\u0926\u093e\u0930",
      "rain.title": "\u092a\u0941\u0922\u0940\u0932 \u0968\u0969 \u0924\u093e\u0938\u093e\u0902\u0924\u0940\u0932 \u0905\u092a\u0947\u0915\u094d\u0937\u093f\u0924 \u092a\u093e\u0909\u0938", "btn.refresh": "\u092a\u0941\u0928\u094d\u0939\u093e \u0924\u092a\u093e\u0938\u093e", "btn.refreshing": "\u0924\u092a\u093e\u0938\u0924 \u0906\u0939\u0947...",
      "search.placeholder": "\u092a\u0941\u0923\u094d\u092f\u093e\u0924\u0940\u0932 \u0906\u092a\u0932\u093e \u092a\u0930\u093f\u0938\u0930 \u0936\u094b\u0927\u093e...",
      "map.title": "\u092a\u0941\u0923\u0947 \u0928\u0915\u093e\u0936\u093e", "map.tab.now": "\u0906\u091c\u091a\u093e \u092a\u093e\u0935\u0938\u093e\u091a\u093e \u0927\u094b\u0915\u093e",
      "map.tab.learned": "\u092a\u093e\u0923\u0940 \u0938\u093e\u091a\u0923\u094d\u092f\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0924\u0941\u0932\u0928\u0947\u0924 \u091c\u093e\u0938\u094d\u0924 \u0905\u0938\u0932\u0947\u0932\u0947 \u092d\u093e\u0917",
      "map.example": "\u0909\u0926\u093e\u0939\u0930\u0923", "map.report": "\u091f\u0947\u0932\u0940\u0917\u094d\u0930\u0945\u092e\u0935\u0930 \u092a\u093e\u0909\u0938/\u092a\u0942\u0930 \u0915\u0933\u0935\u093e", "map.loading": "\u0928\u0915\u093e\u0936\u093e \u0932\u094b\u0921 \u0939\u094b\u0924 \u0906\u0939\u0947...",
      "map.note.now": "\u0930\u0902\u0917 \u0906\u091c\u091a\u0947 \u0905\u092a\u0947\u0915\u094d\u0937\u093f\u0924 \u092a\u093e\u0923\u0940 \u0938\u093e\u0920\u0923\u094d\u092f\u093e\u091a\u093e \u0927\u094b\u0915\u093e \u0926\u093e\u0916\u0935\u0924\u093e\u0924. \u092f\u093e\u091a\u093e \u0905\u0930\u094d\u0925 \u0906\u0924\u094d\u0924\u093e \u092a\u0942\u0930 \u0906\u0932\u0947 \u0906\u0939\u0947 \u0905\u0938\u093e \u0928\u093e\u0939\u0940. \u0939\u093e \u0905\u0927\u093f\u0915\u0943\u0924 \u092a\u0942\u0930 \u0928\u0915\u093e\u0936\u093e \u0928\u093e\u0939\u0940.",
      "map.note.learned": "\u0930\u0902\u0917 \u0968\u0966\u0968\u0968 \u092a\u093e\u0938\u0942\u0928 \u092c\u093e\u0924\u092e\u094d\u092f\u093e\u0902\u092e\u0927\u094d\u092f\u0947 \u0906\u0932\u0947\u0932\u094d\u092f\u093e \u092a\u093e\u0923\u0940 \u0938\u093e\u0920\u0923\u094d\u092f\u093e\u091a\u094d\u092f\u093e \u0935\u0943\u0924\u094d\u0924\u093e\u0902\u0924\u0940\u0932 \u0928\u094b\u0902\u0926\u0940 \u0926\u093e\u0916\u0935\u0924\u093e\u0924. \u0939\u093e \u0918\u091f\u0928\u093e\u0902\u091a\u093e \u0924\u0924\u094d\u0915\u093e\u0932\u0940\u0928 \u0905\u0939\u0935\u093e\u0932 \u0928\u0938\u0942\u0928, \u092e\u093e\u0917\u0940\u0932 \u0928\u094b\u0902\u0926\u0940\u0902\u091a\u093e \u0928\u092e\u0941\u0928\u093e \u0906\u0939\u0947.",
      "legend.now": "\u0906\u091c\u091a\u093e \u0927\u094b\u0915\u093e", "legend.replay": "\u0924\u094d\u092f\u093e \u0926\u093f\u0935\u0936\u0940\u091a\u093e \u0927\u094b\u0915\u093e", "legend.learned": "\u092a\u093e\u0923\u0940 \u0938\u093e\u0920\u0923\u094d\u092f\u093e\u091a\u0940 \u0928\u094b\u0902\u0926 \u0915\u093f\u0924\u0940 \u0935\u0947\u0933\u093e \u0939\u094b\u0924\u0947",
      "legend.lower": "\u0915\u092e\u0940", "legend.higher": "\u091c\u093e\u0938\u094d\u0924", "legend.rarely": "\u0915\u094d\u0935\u091a\u093f\u0924", "legend.often": "\u0935\u093e\u0930\u0902\u0935\u093e\u0930",
      "area.title": "\u0924\u0941\u092e\u091a\u093e \u092a\u0930\u093f\u0938\u0930 \u0936\u094b\u0927\u093e", "area.choose": "\u0906\u092a\u0932\u093e \u092a\u0930\u093f\u0938\u0930 \u0928\u093f\u0935\u0921\u093e", "area.selectAria": "\u0906\u092a\u0932\u093e \u092a\u0930\u093f\u0938\u0930 \u0928\u093f\u0935\u0921\u093e",
      "area.useLocation": "\u092e\u093e\u091d\u0947 \u0938\u094d\u0925\u093e\u0928 \u0935\u093e\u092a\u0930\u093e", "area.hint": "\u0924\u092a\u0936\u0940\u0932\u093e\u0938\u093e\u0920\u0940 \u0935\u0930\u0940\u0932 \u092a\u0930\u093f\u0938\u0930 \u0928\u093f\u0935\u0921\u093e \u0915\u093f\u0902\u0935\u093e \u0928\u0915\u093e\u0936\u093e\u0935\u0930 \u091f\u0945\u092a \u0915\u0930\u093e.",
      "area.riskToday": "\u0906\u091c\u091a\u093e \u092a\u093e\u0935\u0938\u093e\u091a\u093e \u0927\u094b\u0915\u093e", "area.riskThatDay": "\u0924\u094d\u092f\u093e \u0926\u093f\u0935\u0936\u0940\u091a\u093e \u0927\u094b\u0915\u093e", "area.rainNext24": "\u092a\u0941\u0922\u0940\u0932 \u0968\u0969 \u0924\u093e\u0938\u093e\u0902\u0924\u0940\u0932 \u0905\u092a\u0947\u0915\u094d\u0937\u093f\u0924 \u092a\u093e\u0909\u0938",
      "area.pastReports": "\u092e\u093e\u0917\u0940\u0932 \u092a\u0942\u0930 \u0924\u0915\u094d\u0930\u093e\u0930\u0940", "area.residentReports": "\u0930\u0939\u093f\u0935\u093e\u0936\u0940\u0902\u091a\u094d\u092f\u093e \u0924\u0915\u094d\u0930\u093e\u0930\u0940",
      "area.report1": "\u0924\u0915\u094d\u0930\u093e\u0930", "area.reportMany": "\u0924\u0915\u094d\u0930\u093e\u0930\u0940",
      "level.low": "\u0915\u092e\u0940", "level.medium": "\u092e\u0927\u094d\u092f\u092e", "level.high": "\u091c\u093e\u0938\u094d\u0924", "level.unknown": "\u0905\u091c\u094d\u091e\u093e\u0924",
      "prone.unknown": "\u092e\u093e\u0939\u093f\u0924\u0940 \u0928\u093e\u0939\u0940", "prone.often": "\u0935\u093e\u0930\u0902\u0935\u093e\u0930 \u0928\u094b\u0902\u0926 \u0939\u094b\u0924\u0947",
      "prone.sometimes": "\u0915\u0927\u0940\u0915\u0927\u0940 \u0928\u094b\u0902\u0926 \u0939\u094b\u0924\u0947", "prone.rarely": "\u0915\u094d\u0935\u091a\u093f\u0924 \u0928\u094b\u0902\u0926 \u0939\u094b\u0924\u0947",
      "rainword.none": "\u0905\u0902\u0926\u093e\u091c \u0928\u093e\u0939\u0940", "rainword.noRain": "\u092a\u093e\u0935\u0938\u093e\u091a\u093e \u0905\u0902\u0926\u093e\u091c \u0928\u093e\u0939\u0940",
      "rainword.veryLight": "\u0905\u0924\u093f\u0936\u092f \u0939\u0932\u0915\u093e \u092a\u093e\u0909\u0938", "rainword.light": "\u0939\u0932\u0915\u093e \u092a\u093e\u0909\u0938",
      "rainword.moderate": "\u092e\u0927\u094d\u092f\u092e \u092a\u093e\u0909\u0938", "rainword.heavy": "\u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938",
      "gauge.noForecast": "\u0938\u0927\u094d\u092f\u093e \u0905\u0902\u0926\u093e\u091c \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u093e\u0939\u0940.", "gauge.forecastForDay": "\u0924\u094d\u092f\u093e \u0926\u093f\u0935\u0936\u0940\u091a\u093e \u0905\u0902\u0926\u093e\u091c:", "gauge.average": "\u092a\u0941\u0923\u0947 \u0936\u0939\u0930\u093e\u0924\u0940\u0932 \u0938\u0930\u093e\u0938\u0930\u0940:",
      "ago.now": "\u0906\u0924\u094d\u0924\u093e\u091a", "ago.min": "\u092e\u093f\u0928\u093f\u091f\u093e\u0902\u092a\u0942\u0930\u094d\u0935\u0940", "ago.hour": "\u0924\u093e\u0938\u093e\u0902\u092a\u0942\u0930\u094d\u0935\u0940",
      "banner.example": "\u092e\u093e\u0917\u0940\u0932 \u0926\u093f\u0935\u0936\u0940\u091a\u0947 \u0909\u0926\u093e\u0939\u0930\u0923:", "updated.pastDay": "\u092e\u093e\u0917\u0940\u0932 \u0926\u093f\u0935\u0938. \u0915\u093e\u0939\u0940\u0939\u0940 \u092a\u093e\u0920\u0935\u0932\u0947 \u091c\u093e\u0924 \u0928\u093e\u0939\u0940.", "updated.prefix": "\u0936\u0947\u0935\u091f\u091a\u0947 \u0905\u0926\u094d\u092f\u0924\u0928",
      "obs.title": "\u0928\u094b\u0902\u0926\u0932\u0947\u0932\u093e \u092a\u093e\u0909\u0938", "obs.note": "\u092e\u093e\u0917\u0940\u0932 \u0968\u0969 \u0924\u093e\u0938\u093e\u0902\u0924\u0940\u0932 \u0928\u094b\u0902\u0926\u0932\u0947\u0932\u093e \u092a\u093e\u0909\u0938.", "obs.defaultSource": "IMD \u0938\u094d\u091f\u0947\u0936\u0928 \u0921\u0947\u091f\u093e", "obs.updated": "\u0905\u0926\u094d\u092f\u0924\u0928",
      "tips.title": "\u092e\u0940 \u0915\u093e\u092f \u0915\u0930\u093e\u0935\u0947?",
      "tips.dry.1": "\u0906\u091c \u0935\u0947\u0917\u0933\u0940 \u0915\u093e\u0933\u091c\u0940 \u0918\u0947\u0923\u094d\u092f\u093e\u091a\u0940 \u0917\u0930\u091c \u0928\u093e\u0939\u0940.", "tips.dry.2": "\u0906\u0915\u093e\u0936 \u0921\u0945\u0917\u0933\u0932\u093e \u0924\u0930 \u092a\u0941\u0928\u094d\u0939\u093e \u092a\u093e\u0939\u093e.",
      "tips.low.1": "\u0939\u0932\u0915\u093e \u092a\u093e\u0909\u0938 \u0936\u0915\u094d\u092f \u0906\u0939\u0947, \u091b\u0924\u094d\u0930\u0940 \u091c\u0935\u0933 \u0920\u0947\u0935\u093e.", "tips.low.2": "\u091c\u094b\u0930\u0926\u093e\u0930 \u092a\u093e\u0909\u0938 \u0939\u094b\u0923\u094d\u092f\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0915\u092e\u0940 \u0906\u0939\u0947, \u0924\u0930\u0940\u0939\u0940 \u0928\u0902\u0924\u0930 \u092a\u0941\u0928\u094d\u0939\u093e \u092a\u093e\u0939\u093e.",
      "tips.watch.1": "\u092a\u093e\u0909\u0938\u093e\u091a\u0947 \u0938\u093e\u0939\u093f\u0924\u094d\u092f \u0938\u094b\u092c\u0924 \u0920\u0947\u0935\u093e \u0906\u0923\u093f \u0935\u0947\u0933 \u0935\u093e\u0922\u0935\u093e.", "tips.watch.2": "\u091c\u093e\u0938\u094d\u0924 \u092a\u093e\u0923\u0940 \u0938\u093e\u091a\u0923\u093e\u0930\u0940 \u0920\u093f\u0915\u093e\u0923\u0947 \u0906\u0923\u093f \u092d\u0941\u092f\u093e\u0930\u0940 \u092e\u093e\u0930\u094d\u0917 \u091f\u093e\u0933\u093e.",
      "tips.high.1": "\u092d\u0941\u092f\u093e\u0930\u0940 \u092e\u093e\u0930\u094d\u0917, \u0938\u0916\u0932 \u0930\u0938\u094d\u0924\u0947 \u0906\u0923\u093f \u0928\u0926\u0940\u0915\u093e\u0920\u091a\u093e \u092a\u0930\u093f\u0938\u0930 \u091f\u093e\u0933\u093e.", "tips.high.2": "\u0905\u0924\u094d\u092f\u0902\u0924 \u0906\u0935\u0936\u094d\u092f\u0915 \u0928\u0938\u0932\u094d\u092f\u093e\u0938 \u092a\u094d\u0930\u0935\u093e\u0938 \u091f\u093e\u0933\u093e.",
      "tips.none.1": "\u0938\u0927\u094d\u092f\u093e \u0905\u0902\u0926\u093e\u091c \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u093e\u0939\u0940.", "tips.none.2": "\u092a\u094d\u0930\u0935\u093e\u0938 \u0915\u0930\u0923\u094d\u092f\u093e\u092a\u0942\u0930\u094d\u0935\u0940 IMD \u091a\u0947 \u0905\u0926\u094d\u092f\u093e\u0935\u0924 \u092a\u093e\u0939\u093e.",
      "tips.floodwater": "\u092a\u0942\u0930\u093e\u091a\u094d\u092f\u093e \u092a\u093e\u0923\u094d\u092f\u093e\u0924\u0942\u0928 \u0915\u0927\u0940\u0939\u0940 \u091a\u093e\u0932\u0942 \u0915\u093f\u0902\u0935\u093e \u0917\u093e\u0921\u0940 \u091a\u093e\u0932\u0935\u0942 \u0928\u0915\u093e.",
      "rep.hiddenInExample": "\u0909\u0926\u093e\u0939\u0930\u0923\u093e\u0902\u092e\u0927\u094d\u092f\u0947 \u0930\u0939\u093f\u0935\u093e\u0936\u0940\u0902\u091a\u094d\u092f\u093e \u0924\u0915\u094d\u0930\u093e\u0930\u0940 \u0926\u093e\u0916\u0935\u0932\u094d\u092f\u093e \u091c\u093e\u0924 \u0928\u093e\u0939\u0940\u0924.", "rep.none": "\u0938\u0927\u094d\u092f\u093e \u0930\u0939\u093f\u0935\u093e\u0936\u0940\u0902\u091a\u094d\u092f\u093e \u0924\u0915\u094d\u0930\u093e\u0930\u0940 \u0928\u093e\u0939\u0940\u0924.",
      "rep.flood1": "\u092a\u0942\u0930 \u0924\u0915\u094d\u0930\u093e\u0930", "rep.floodMany": "\u092a\u0942\u0930 \u0924\u0915\u094d\u0930\u093e\u0930\u0940", "rep.and": "\u0906\u0923\u093f", "rep.rain1": "\u092a\u093e\u0909\u0938 \u0924\u0915\u094d\u0930\u093e\u0930", "rep.rainMany": "\u092a\u093e\u0909\u0938 \u0924\u0915\u094d\u0930\u093e\u0930\u0940",
      "rep.fromResidents": "\u0930\u0939\u093f\u0935\u093e\u0936\u0940\u0902\u0915\u0921\u0942\u0928 (\u0905\u092a\u0941\u0937\u094d\u091f\u0940).",
      "sat.title": "\u0909\u092a\u0917\u094d\u0930\u0939\u093e\u0935\u0930\u0940\u0932 \u0922\u0917\u093e\u0902\u091a\u0947 \u0928\u093f\u0930\u0940\u0915\u094d\u0937\u0923", "sat.playLoop": "\u0924\u0940\u0928 \u0924\u093e\u0938\u093e\u0902\u091a\u0940 \u0935\u094d\u0939\u093f\u0921\u093f\u0913 \u092a\u093e\u0939\u093e",
      "sat.unavailable": "\u0938\u0927\u094d\u092f\u093e \u0909\u092a\u0917\u094d\u0930\u0939 \u092a\u094d\u0930\u0924\u092e\u093e \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u093e\u0939\u0940.",
      "sat.noColdCloud": "\u0936\u0947\u0935\u091f\u091a\u094d\u092f\u093e \u092a\u094d\u0930\u0924\u092e\u0947\u092e\u0927\u094d\u092f\u0947 \u092a\u0941\u0923\u094d\u092f\u093e\u0935\u0930 \u0916\u0942\u092a \u0925\u0902\u0921 \u0922\u0917 \u0906\u0922\u0933\u0932\u0947 \u0928\u093e\u0939\u0940.",
      "sat.coldCloudNearby": "\u0936\u0947\u0935\u091f\u091a\u094d\u092f\u093e \u092a\u094d\u0930\u0924\u092e\u0947\u092e\u0927\u094d\u092f\u0947 \u091c\u0935\u0933\u092a\u093e\u0938 \u0916\u0942\u092a \u0925\u0902\u0921 \u0922\u0917 \u0926\u093f\u0938\u0924 \u0906\u0939\u0947. \u0939\u0947 \u092b\u0915\u094d\u0924 \u0922\u0917\u093e\u091a\u0947 \u0924\u093e\u092a\u092e\u093e\u0928 \u0926\u093e\u0916\u0935\u0924\u0947, \u092a\u0941\u0937\u094d\u091f\u0940 \u092a\u093e\u0909\u0938 \u0928\u0935\u094d\u0939\u0947.",
      "sat.captured": "\u092a\u094d\u0930\u0924\u092e\u093e \u0918\u0947\u0924\u0932\u0940", "sat.note": "\u0909\u092a\u0917\u094d\u0930\u0939 \u092a\u094d\u0930\u0924\u092e\u093e \u0922\u0917\u093e\u091a\u0947 \u0924\u093e\u092a\u092e\u093e\u0928 \u0906\u0923\u093f \u0930\u091a\u0928\u093e \u0926\u093e\u0916\u0935\u0924\u0947, \u092a\u0941\u0937\u094d\u091f\u0940 \u092a\u093e\u0909\u0938 \u0928\u0935\u094d\u0939\u0947.",
      "loop.loading": "\u0932\u094b\u0921 \u0939\u094b\u0924 \u0906\u0939\u0947...", "loop.preparing": "\u0935\u094d\u0939\u093f\u0921\u093f\u0913 \u0905\u091c\u0942\u0928 \u0924\u092f\u093e\u0930 \u0939\u094b\u0924 \u0906\u0939\u0947. \u0925\u094b\u0921\u094d\u092f\u093e \u0935\u0947\u0933\u093e\u0928\u0947 \u092a\u0941\u0928\u094d\u0939\u093e \u092a\u094d\u0930\u092f\u0924\u094d\u0928 \u0915\u0930\u093e.",
      "loop.showLatest": "\u0905\u0932\u0940\u0915\u0921\u0940\u0932 \u092a\u094d\u0930\u0924\u093f\u092e\u093e \u0926\u093e\u0916\u0935\u093e", "loop.last3h": "\u0936\u0947\u0935\u091f\u091a\u094d\u092f\u093e \u0924\u0940\u0928 \u0924\u093e\u0938\u093e\u0902\u091a\u0947, \u0926\u0930 \u0967\u0966 \u092e\u093f\u0928\u093f\u091f\u093e\u0902\u0928\u0940 \u090f\u0915 \u091a\u093f\u0924\u094d\u0930.", "loop.unavailable": "\u0938\u0927\u094d\u092f\u093e \u0935\u094d\u0939\u093f\u0921\u093f\u0913 \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u093e\u0939\u0940.",
      "how.title": "\u0939\u0947 \u0915\u0938\u0947 \u0915\u093e\u092e \u0915\u0930\u0924\u0947?",
      "how.1": "\u0906\u092e\u094d\u0939\u0940 \u0905\u0928\u0947\u0915 \u0939\u0935\u093e\u092e\u093e\u0928 \u092e\u0949\u0921\u0947\u0932\u094d\u0938\u0902\u0927\u0942\u0928 \u092a\u093e\u0909\u0938\u093e\u091a\u093e \u0905\u0902\u0926\u093e\u091c \u0918\u0947\u0924\u094b \u0906\u0923\u093f \u0924\u094d\u092f\u093e\u091a\u0940 \u0938\u0930\u093e\u0938\u0930\u0940 \u0915\u093e\u0922\u0924\u094b.",
      "how.2": "\u092a\u0941\u0923\u094d\u092f\u093e\u091a\u094d\u092f\u093e \u0916\u0930\u094d\u092f\u093e \u092a\u093e\u0909\u0938 \u0928\u094b\u0902\u0926\u0940\u0936\u0940 \u0924\u0941\u0932\u0928\u093e \u0915\u0930\u0942\u0928 \u0906\u092e\u094d\u0939\u0940 \u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938\u093e\u091a\u094d\u092f\u093e \u0936\u0915\u094d\u092f\u0924\u0947\u091a\u093e \u0905\u0902\u0926\u093e\u091c \u0918\u0947\u0924\u094b.",
      "how.3": "\u0928\u0915\u093e\u0936\u093e \u0906\u091c\u091a\u093e \u0927\u094b\u0915\u093e \u0906\u0923\u093f \u091c\u093f\u0925\u0947 \u092a\u093e\u0923\u0940 \u0938\u093e\u0920\u0923\u094d\u092f\u093e\u091a\u0940 \u0928\u094b\u0902\u0926 \u0935\u093e\u0930\u0902\u0935\u093e\u0930 \u0939\u094b\u0924\u0947 \u0924\u0947 \u092d\u093e\u0917 \u0926\u093e\u0916\u0935\u0924\u094b.",
      "how.4": "\u091f\u0947\u0932\u0940\u0917\u094d\u0930\u0945\u092e\u0935\u0930\u0940\u0932 \u0930\u0939\u093f\u0935\u093e\u0936\u0940\u0902\u091a\u094d\u092f\u093e \u0924\u0915\u094d\u0930\u093e\u0930\u0940 \u092e\u0949\u0921\u0947\u0932\u0932\u093e \u091a\u0941\u0915\u0932\u0947\u0932\u0947 \u0918\u091f\u0915 \u092d\u0930\u0942\u0928 \u0915\u093e\u0922\u0924\u093e\u0924.",
      "how.5": "\u0916\u0921\u0915\u0935\u093e\u0938\u0932\u093e \u0906\u0923\u093f \u0935\u0930\u0940\u0932 \u0927\u0930\u0923\u0915\u094d\u0937\u0947\u0924\u094d\u0930\u093e\u0924\u0940\u0932 \u0905\u0902\u0926\u093e\u091c\u093f\u0924 \u092a\u093e\u0909\u0938 \u0939\u0947 \u0905\u0902\u0926\u093e\u091c\u093f\u0924 \u092a\u093e\u0909\u0938\u093e\u0935\u0930 \u0906\u0927\u093e\u0930\u093f\u0924 \u0906\u0939\u0947\u0924, \u0925\u0947\u091f \u0927\u0930\u0923 \u0938\u094b\u0921\u0924\u093e \u0928\u093e\u0939\u0940\u0924, \u091c\u094b\u092a\u0930\u094d\u092f\u0902\u0924 \u0935\u0947\u0917\u0933\u0947 \u0928\u092e\u0942\u0926 \u0915\u0947\u0932\u0947 \u0928\u093e\u0939\u0940.",
      "how.disclaimer": "\u0939\u0947 \u0935\u093f\u0926\u094d\u092f\u093e\u0930\u094d\u0925\u094d\u092f\u093e\u091a\u0947 \u092a\u094d\u0930\u093e\u0924\u094d\u092f\u0915\u094d\u0937\u093f\u0915 \u0905\u0902\u0917 \u0906\u0939\u0947. \u0939\u0947 \u092a\u0942\u0930 \u0928\u0935\u094d\u0939\u0947, \u092a\u093e\u0909\u0938\u093e\u091a\u093e \u0905\u0902\u0926\u093e\u091c \u0918\u0947\u0924\u0947. \u0939\u0940 \u0905\u0927\u093f\u0915\u0943\u0924 \u0939\u0935\u093e\u092e\u093e\u0928 \u0938\u0942\u091a\u0928\u093e \u0915\u093f\u0902\u0935\u093e \u0907\u0936\u093e\u0930\u093e \u0928\u093e\u0939\u0940.",
      "how.example.title": "\u090f\u0915 \u0909\u0926\u093e\u0939\u0930\u0923 \u092a\u0939\u093e", "how.example.sub": "\u0939\u0947 \u092a\u093e\u0928 \u0924\u094d\u092f\u093e \u0926\u093f\u0935\u0936\u0940 \u0915\u093e\u092f \u0926\u093e\u0916\u0935\u0924 \u0939\u094b\u0924\u0947 \u0939\u0947 \u092a\u093e\u0939\u0923\u094d\u092f\u093e\u0938\u093e\u0920\u0940 \u0916\u0930\u094d\u092f\u093e \u092d\u0942\u0924\u0915\u093e\u0933\u093e\u0924\u0940\u0932 \u0926\u093f\u0935\u0938 \u092a\u0941\u0928\u094d\u0939\u093e \u092a\u093e\u0939\u093e. \u0915\u094b\u0923\u093e\u0932\u093e\u0939\u0940 \u0915\u093e\u0939\u0940 \u092a\u093e\u0920\u0935\u0932\u0947 \u091c\u093e\u0924 \u0928\u093e\u0939\u0940.",
      "how.example.btn": "\u0909\u0926\u093e\u0939\u0930\u0923 \u0926\u093e\u0916\u0935\u093e", "how.example.selectAria": "\u090f\u0916\u093e\u0926\u093e \u092e\u093e\u0917\u0940\u0932 \u0926\u093f\u0935\u0938 \u0928\u093f\u0935\u0921\u093e",
      "official.title": "\u0905\u0927\u093f\u0915\u0943\u0924 \u092e\u093e\u0939\u093f\u0924\u0940", "official.body": "\u0905\u0927\u093f\u0915\u0943\u0924 \u0905\u0902\u0926\u093e\u091c \u0906\u0923\u093f \u0907\u0936\u093e\u0930\u093e\u0902\u0938\u093e\u0920\u0940 \u092d\u093e\u0930\u0924\u0940\u092f \u0939\u0935\u093e\u092e\u093e\u0928 \u0916\u093e\u0924\u0947 (IMD) \u092a\u0939\u093e.",
      "official.open": "IMD \u0909\u0918\u0921\u093e", "official.day": "\u0926\u093f\u0935\u0938", "official.districtBulletin": "IMD \u091c\u093f\u0932\u094d\u0939\u093e \u0938\u0942\u091a\u0928\u093e", "official.issued": "\u091c\u093e\u0930\u0940 \u0915\u0947\u0932\u0947\u0932\u0947", "official.nowcast": "IMD \u0924\u093e\u0924\u094d\u0915\u093e\u0933\u0940\u0928 \u0905\u0902\u0926\u093e\u091c",
      "footer.about": "\u0935\u093f\u0937\u092f\u0940, \u0921\u0947\u091f\u093e \u0938\u094d\u0930\u094b\u0924 \u0906\u0923\u093f \u0917\u094b\u092a\u0928\u0940\u092f\u0924\u093e", "footer.notOfficial": "\u0939\u0940 \u0905\u0927\u093f\u0915\u0943\u0924 \u0939\u0935\u093e\u092e\u093e\u0928 \u0938\u0942\u091a\u0928\u093e \u0915\u093f\u0902\u0935\u093e \u0907\u0936\u093e\u0930\u093e \u0928\u093e\u0939\u0940.",
      "search.noMatch": "\u0924\u094d\u092f\u093e \u0936\u094b\u0927\u093e\u0936\u0940 \u091c\u0941\u0933\u0923\u093e\u0930\u093e \u092a\u0930\u093f\u0938\u0930 \u0928\u093e\u0939\u0940.", "lang.name": "\u092e\u0930\u093e\u0920\u0940",
      "locate.mapLoading": "\u0928\u0915\u093e\u0936\u093e \u0905\u091c\u0942\u0928 \u0932\u094b\u0921 \u0939\u094b\u0924 \u0906\u0939\u0947. \u0925\u094b\u0921\u094d\u092f\u093e \u0935\u0947\u0933\u093e\u0928\u0947 \u092a\u0941\u0928\u094d\u0939\u093e \u092a\u094d\u0930\u092f\u0924\u094d\u0928 \u0915\u0930\u093e.",
      "locate.noGeolocation": "\u0924\u0941\u092e\u091a\u093e \u092c\u094d\u0930\u093e\u0909\u091d\u0930 \u0938\u094d\u0925\u093e\u0928 \u0936\u0947\u0905\u0930 \u0915\u0930\u0942 \u0936\u0915\u0924 \u0928\u093e\u0939\u0940. \u092f\u093e\u0926\u0940\u0924\u0942\u0928 \u0906\u092a\u0932\u093e \u092a\u0930\u093f\u0938\u0930 \u0928\u093f\u0935\u0921\u093e.",
      "locate.finding": "\u0924\u0941\u092e\u091a\u0947 \u0938\u094d\u0925\u093e\u0928 \u0936\u094b\u0927\u0924 \u0906\u0939\u094b\u0924...",
      "locate.outsidePune": "\u0924\u0941\u092e\u094d\u0939\u0940 \u092a\u0941\u0923\u094d\u092f\u093e\u091a\u094d\u092f\u093e \u092c\u093e\u0939\u0947\u0930 \u0905\u0938\u0932\u094d\u092f\u093e\u0938\u093e\u0930\u0916\u0947 \u0926\u093f\u0938\u0924 \u0906\u0939\u093e\u0924. \u0924\u0941\u092e\u094d\u0939\u0940 \u0924\u0930\u0940\u0939\u0940 \u0928\u0915\u093e\u0936\u093e\u0935\u0930\u0940\u0932 \u0915\u094b\u0923\u0924\u093e\u0939\u0940 \u092d\u093e\u0917 \u091f\u0945\u092a \u0915\u0930\u0942 \u0936\u0915\u0924\u093e.",
      "locate.notShared": "\u0938\u094d\u0925\u093e\u0928 \u0936\u0947\u0905\u0930 \u0915\u0947\u0932\u0947 \u0917\u0947\u0932\u0947 \u0928\u093e\u0939\u0940. \u0928\u0915\u093e\u0936\u093e\u0935\u0930 \u0906\u092a\u0932\u093e \u092a\u0930\u093f\u0938\u0930 \u091f\u0945\u092a \u0915\u0930\u093e \u0915\u093f\u0902\u0935\u093e \u092f\u093e\u0926\u0940\u0924\u0942\u0928 \u0928\u093f\u0935\u0921\u093e.",
      "hero.watchHeadline": "\u092a\u093e\u0935\u0938\u093e\u091a\u0940 \u0938\u0942\u091a\u0928\u093e \u0938\u0915\u094d\u0930\u093f\u092f \u0906\u0939\u0947", "hero.watchSub": "\u092a\u0941\u0923\u094d\u092f\u093e\u091a\u094d\u092f\u093e \u0915\u093e\u0939\u0940 \u092d\u093e\u0917\u093e\u0924 \u0906\u0923\u093f \u0927\u0930\u0923 \u0915\u094d\u0937\u0947\u0924\u094d\u0930\u093e\u0924 \u0905\u0902\u0926\u093e\u091c\u093f\u0924 \u092a\u093e\u0909\u0938 \u0932\u0915\u094d\u0937\u093e\u0924 \u0918\u0947\u0923\u094d\u092f\u093e\u0938\u093e\u0930\u0916\u093e \u0906\u0939\u0947. \u0939\u0940 \u0905\u0927\u093f\u0915\u0943\u0924 \u0939\u0935\u093e\u092e\u093e\u0928 \u0938\u0942\u091a\u0928\u093e \u0928\u093e\u0939\u0940.",
      "hero.highHeadline": "\u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u091c\u093e\u0938\u094d\u0924", "hero.highSub": "\u0906\u091c \u092a\u094d\u0930\u0935\u093e\u0938\u093e\u091a\u0947 \u0928\u093f\u092f\u094b\u091c\u0928 \u0915\u093e\u0933\u091c\u0940\u092a\u0942\u0930\u094d\u0935\u0915 \u0915\u0930\u093e \u0906\u0923\u093f \u0938\u0916\u0932 \u0930\u0938\u094d\u0924\u0947 \u091f\u093e\u0933\u093e.",
      "hero.watchBandHeadline": "\u092a\u093e\u0909\u0938 \u092f\u0947\u0923\u094d\u092f\u093e\u091a\u094d\u092f\u093e \u0935\u093e\u091f\u0947\u0935\u0930 \u0906\u0939\u0947", "hero.watchBandSub": "\u091b\u0924\u094d\u0930\u0940/\u0930\u0947\u0928\u0915\u094b\u091f \u0938\u094b\u092c\u0924 \u0920\u0947\u0935\u093e \u0906\u0923\u093f \u092a\u094d\u0930\u0935\u093e\u0938\u093e\u0938\u093e\u0920\u0940 \u0925\u094b\u0921\u093e \u091c\u093e\u0938\u094d\u0924 \u0935\u0947\u0933 \u0927\u0930\u093e.",
      "hero.dryHeadline": "\u0906\u091c\u091a\u093e \u0926\u093f\u0935\u0938 \u0915\u094b\u0930\u0921\u093e \u0930\u093e\u0939\u0923\u094d\u092f\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0906\u0939\u0947", "hero.lightPossible": "\u0939\u0932\u0915\u093e \u092a\u093e\u0909\u0938 \u0936\u0915\u094d\u092f", "hero.lowSub": "\u092a\u0941\u0922\u0940\u0932 \u0968\u0969 \u0924\u093e\u0938\u093e\u0902\u0924 \u092a\u0941\u0923\u094d\u092f\u093e\u0924 \u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0935\u0938\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0915\u092e\u0940 \u0906\u0939\u0947.",
      "hero.unavailableHeadline": "\u0905\u0902\u0926\u093e\u091c \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u093e\u0939\u0940", "hero.unavailableSub": "\u0938\u0927\u094d\u092f\u093e \u0905\u0902\u0926\u093e\u091c \u0909\u092a\u0932\u092c\u094d\u0927 \u0928\u093e\u0939\u0940. \u0915\u0943\u092a\u092f\u093e \u0905\u0927\u093f\u0915\u0943\u0924 IMD \u0905\u0926\u094d\u092f\u093e\u0935\u0924 \u092a\u0939\u093e.",
      "hero.heavyFallenHeadline": "\u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938 \u092a\u0921\u0932\u093e \u0906\u0939\u0947", "hero.fallenHeadline": "\u092a\u093e\u0909\u0938 \u092a\u0921\u0932\u093e \u0906\u0939\u0947",
      "hero.recorded": "\u092f\u0947\u0925\u0947 \u0928\u094b\u0902\u0926", "hero.mmLast24h": "\u092e\u093f.\u092e\u0940. \u092e\u093e\u0917\u0940\u0932 \u0968\u0969 \u0924\u093e\u0938\u093e\u0902\u0924.",
      "hero.waterloggingExpected": "\u092a\u093e\u0923\u0940 \u0938\u093e\u091a\u0923\u0947 \u0906\u0923\u093f \u0935\u093e\u0939\u0924\u0942\u0915 \u0915\u094b\u0902\u0921\u0940\u0924 \u0939\u094b\u0923\u094d\u092f\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0906\u0939\u0947.", "hero.roadsWet": "\u0915\u093e\u0939\u0940 \u0920\u093f\u0915\u093e\u0923\u0940 \u0930\u0938\u094d\u0924\u0947 \u0913\u0932\u0947 \u0905\u0938\u0942 \u0936\u0915\u0924\u093e\u0924.",
      "hero.residentsReport": "\u0930\u0939\u093f\u0935\u093e\u0936\u0940 \u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938 \u0938\u093e\u0902\u0917\u0924\u093e\u0924", "hero.residentsIn": "\u0930\u0939\u093f\u0935\u093e\u0938\u0940", "hero.areasReport": "\u092d\u093e\u0917\u093e\u0902\u092e\u0927\u094d\u092f\u0947 \u0917\u0947\u0932\u094d\u092f\u093e ९० \u092e\u093f\u0928\u093f\u091f\u093e\u0902\u0924 \u0938\u0924\u0924 \u0915\u093f\u0902\u0935\u093e \u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938 \u092a\u0921\u0924 \u0905\u0938\u0932\u094d\u092f\u093e\u091a\u0947 \u0938\u093e\u0902\u0917\u0924\u093e\u0924. \u0905\u091c\u0942\u0928 \u0916\u093e\u0924\u094d\u0930\u0940 \u0915\u0947\u0932\u0947\u0932\u0947 \u0928\u093e\u0939\u0940.",
      "hero.satelliteNote": "\u0916\u093e\u0932\u0940\u0932 \u0909\u092a\u0917\u094d\u0930\u0939 \u0926\u0943\u0936\u094d\u092f\u093e\u0924 \u091c\u0935\u0933\u092a\u093e\u0938 \u0922\u0917 \u0926\u093f\u0938\u0924 \u0906\u0939\u0947\u0924; \u092f\u093e\u091a\u093e \u0905\u0930\u094d\u0925 \u0928\u0947\u0939\u092e\u0940\u091a \u092a\u093e\u0909\u0938 \u092a\u0921\u0947\u0932 \u0905\u0938\u093e \u0928\u093e\u0939\u0940.",
      "hero.replayHighHeadline": "\u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u091c\u093e\u0938\u094d\u0924 \u0939\u094b\u0924\u0940", "hero.replayWatchHeadline": "\u092a\u093e\u0909\u0938 \u0939\u094b\u0923\u094d\u092f\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0939\u094b\u0924\u0940", "hero.replayLowHeadline": "\u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e \u0915\u092e\u0940 \u0926\u093f\u0938\u0924 \u0939\u094b\u0924\u0940",
      "hero.replayWhatFell": "\u0924\u094d\u092f\u093e \u0926\u093f\u0935\u0936\u0940 \u0926\u092a\u094d\u092f\u093e\u0927\u093f\u0915 \u092a\u0921\u0932\u0947\u0932\u093e \u092a\u093e\u0909\u0938:", "hero.replayAverage": "\u092e\u093f.\u092e\u0940. \u0938\u0930\u093e\u0938\u0930\u0940, \u092a\u0930\u093f\u0938\u0930\u093e\u0924", "hero.replayUpTo": "\u091c\u093e\u0938\u094d\u0924\u0940\u0924 \u091c\u093e\u0938\u094d\u0924", "hero.replayWettest": "\u092e\u093f.\u092e\u0940. \u0938\u0930\u094d\u0935\u093e\u0927\u093f\u0915 \u092a\u093e\u0909\u0938 \u0905\u0938\u0932\u0947\u0932\u094d\u092f\u093e \u0920\u093f\u0915\u093e\u0923\u0940.",
      "chip.rainWatch": "\u092a\u093e\u0935\u0938\u093e\u091a\u0940 \u0938\u0942\u091a\u0928\u093e", "chip.highChance": "\u091c\u093e\u0938\u094d\u0924 \u0936\u0915\u094d\u092f\u0924\u093e", "chip.moderateChance": "\u092e\u0927\u094d\u092f\u092e \u0936\u0915\u094d\u092f\u0924\u093e", "chip.lowChance": "\u0915\u092e\u0940 \u0936\u0915\u094d\u092f\u0924\u093e",
      "chip.noEstimate": "\u0905\u0902\u0926\u093e\u091c \u0928\u093e\u0939\u0940", "chip.heavyRecorded": "\u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0909\u0938 \u0928\u094b\u0902\u0926\u0932\u093e", "chip.rainRecorded": "\u092a\u093e\u0909\u0938 \u0928\u094b\u0902\u0926\u0932\u093e", "chip.residentReports": "\u0930\u0939\u093f\u0935\u093e\u0936\u0940 \u0924\u0915\u094d\u0930\u093e\u0930\u0940",
      "aria.chanceOfHeavyRain": "\u092a\u0941\u0922\u0940\u0932 \u0968\u0969 \u0924\u093e\u0938\u093e\u0902\u0924\u0940\u0932 \u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0935\u0938\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e:", "aria.noEstimate": "\u0905\u0902\u0926\u093e\u091c \u0928\u093e\u0939\u0940", "aria.exampleDay": "\u0909\u0926\u093e\u0939\u0930\u0923 \u0926\u093f\u0935\u0938. \u092e\u0941\u0938\u0933\u0927\u093e\u0930 \u092a\u093e\u0935\u0938\u093e\u091a\u0940 \u0936\u0915\u094d\u092f\u0924\u093e:"
    }
  };
  const LANG = {cur: "en"};
  function t(key) { const d = I18N[LANG.cur] || I18N.en; return (key in d ? d[key] : I18N.en[key]) || key; }
  function applyLang() {
    document.querySelectorAll("[data-i18n]").forEach(e => { e.textContent = t(e.dataset.i18n); });
    const placeholderOpt = $("ward").options[0];
    if (placeholderOpt && placeholderOpt.value === "") placeholderOpt.textContent = t("area.choose");
    setRefreshLabel();
    document.querySelectorAll("[data-i18n-ph]").forEach(e => { e.placeholder = t(e.dataset.i18nPh); });
    document.querySelectorAll("[data-i18n-aria]").forEach(e => { e.setAttribute("aria-label", t(e.dataset.i18nAria)); });
    document.documentElement.lang = LANG.cur;
    document.getElementById("langEn").classList.toggle("on", LANG.cur === "en");
    document.getElementById("langMr").classList.toggle("on", LANG.cur === "mr");
    if (MAP.shape) { recolor(); }
    render();
  }
  function setLang(l) { if (l !== "en" && l !== "mr") return; LANG.cur = l; try { localStorage.setItem("puneRainwatchLang", l); } catch (e) {} applyLang(); }

  const levelWord = (l, s) => { const w = l ? String(l).toLowerCase() : (s === null || s === undefined ? "" : s < 0.4 ? "low" : s < 0.6 ? "elevated" : "high"); return w === "low" || w === "guarded" ? t("level.low") : w === "elevated" || w === "moderate" ? t("level.medium") : w ? t("level.high") : t("level.unknown"); };
  const proneWord = v => v === null || v === undefined ? t("prone.unknown") : v >= 0.75 ? t("prone.often") : v >= 0.4 ? t("prone.sometimes") : t("prone.rarely");
  const rainWord = v => { const n = num(v); return n === null ? t("rainword.none") : n < 0.5 ? t("rainword.noRain") : n < 2.5 ? t("rainword.veryLight") : n < 15.6 ? t("rainword.light") : n < 64.5 ? t("rainword.moderate") : t("rainword.heavy"); };

  function TIPS_for(key) {
    const k = key || "none";
    return [t("tips." + k + ".1"), t("tips." + k + ".2")];
  }

  function applyHero(h) {
    document.body.dataset.band = h.tint || "none";
    $("headline").textContent = h.headline;
    $("subline").textContent = h.sub;
    $("pillText").textContent = /chance$/.test(h.chip) ? h.chip + " of heavy rain" : h.chip;
    $("meter").setAttribute("aria-label", h.aria);
    $("chance").textContent = h.label ? t("aria.chanceOfHeavyRain") + " " + h.label : "";
    const tips = TIPS_for((h.tips || "none").toLowerCase());
    $("tips").replaceChildren(...tips.concat([t("tips.floodwater")]).map(txt => el("li", txt)));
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
      headline = t("hero.watchHeadline"); sub = t("hero.watchSub");
      tint = band === "High" ? "High" : "Watch"; chip = t("chip.rainWatch"); tips = band === "High" ? "High" : "Watch";
    } else if (band === "High") {
      headline = t("hero.highHeadline"); sub = t("hero.highSub"); tint = "High"; chip = t("chip.highChance"); tips = "High";
    } else if (band === "Watch") {
      headline = t("hero.watchBandHeadline"); sub = t("hero.watchBandSub"); tint = "Watch"; chip = t("chip.moderateChance"); tips = "Watch";
    } else if (band === "Low") {
      const dry = city24 !== null && city24 < 1;
      headline = dry ? t("hero.dryHeadline") : t("hero.lightPossible"); sub = t("hero.lowSub"); tint = "Low"; chip = t("chip.lowChance"); tips = dry ? "dry" : "Low";
    } else {
      headline = t("hero.unavailableHeadline"); sub = t("hero.unavailableSub"); tint = "none"; chip = t("chip.noEstimate"); tips = "none";
    }
    const ob = OBS.stations.reduce((a, s) => !a || s.mm > a.mm ? s : a, null);
    if (ob && ob.mm >= 15 && (tint === "Low" || tint === "none")) {
      const heavy = ob.mm >= 30;
      headline = heavy ? t("hero.heavyFallenHeadline") : t("hero.fallenHeadline");
      sub = ob.station + " " + t("hero.recorded") + " " + ob.mm.toFixed(1) + " " + t("hero.mmLast24h") + " " + (heavy ? t("hero.waterloggingExpected") : t("hero.roadsWet"));
      chip = heavy ? t("chip.heavyRecorded") : t("chip.rainRecorded");
      tint = ob.mm >= 60 ? "High" : heavy ? "Watch" : "Low";
      tips = tint === "none" ? "Low" : tint;
    }
    const rr = REP.rainRecent;
    if (rr && rr.people >= 3 && rr.wards >= 2 && (tint === "Low" || tint === "none") && headline !== t("hero.heavyFallenHeadline") && headline !== t("hero.fallenHeadline")) {
      headline = t("hero.residentsReport");
      sub = rr.people + " " + t("hero.residentsIn") + " " + rr.wards + " " + t("hero.areasReport");
      chip = t("chip.residentReports"); tint = "Watch"; tips = "Watch";
    }
    if (SW.available && (SW.level === "ACTIVE" || SW.level === "WATCH") && (tint === "Low" || tint === "none")) {
      sub = sub + " " + t("hero.satelliteNote");
    }
    return {headline, sub, tint, chip, tips, label, aria: t("aria.chanceOfHeavyRain") + " " + (label || t("aria.noEstimate"))};
  }

  function replayHero(d) {
    const hc = d.heavy_rain_chance;
    const map = {High: ["hero.replayHighHeadline", "chip.highChance"], Watch: ["hero.replayWatchHeadline", "chip.moderateChance"], Low: ["hero.replayLowHeadline", "chip.lowChance"]};
    const m = map[hc.band];
    return {headline: t(m[0]), sub: t("hero.replayWhatFell") + " " + d.actual.regional_mean_mm + " " + t("hero.replayAverage") + ", " + t("hero.replayUpTo") + " " + d.actual.highest_cell_mm + " " + t("hero.replayWettest"),
      tint: hc.band, chip: t(m[1]), tips: hc.band, label: hc.percent_label, aria: t("aria.exampleDay") + " " + hc.percent_label};
  }

  function renderGauge() {
    const r = state.replay;
    const v = r ? r.inputs.local_24h_mm : (state.fc && state.fc.inputs ? state.fc.inputs.average_forecast_24h_mm : null);
    $("rainWord").textContent = rainWord(v);
    $("gaugeFill").style.width = (num(v) === null ? 0 : clamp(num(v) / 65, 0, 1) * 100) + "%";
    $("rainMm").textContent = num(v) === null ? t("gauge.noForecast") : (r ? t("gauge.forecastForDay") : t("gauge.average")) + " " + mm(v) + " mm";
  }

  function render() {
    const r = state.replay;
    $("banner").hidden = !r;
    if (r) $("bannerText").textContent = t("banner.example") + " " + r.label;
    applyHero(r ? replayHero(r) : liveHero());
    const upd = timeOnly(state.fc && state.fc.inputs && state.fc.inputs.fetched_at_local);
    $("updated").textContent = r ? t("updated.pastDay") : (upd ? t("updated.prefix") + " " + upd : "");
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
        const labels = (r.days || []).filter(d => d.warning_present).flatMap(d => (d.warnings || []).filter(w => w.code !== 1).map(w => t("official.day") + " " + d.day_number + ": " + w.label));
        if (labels.length) bits.push(t("official.districtBulletin") + ": " + labels.join(" · ") + " (" + t("official.issued") + " " + dateTime(r.issued_at_local) + ").");
      }
    }
    const recs = nc && Array.isArray(nc.records) ? nc.records : [];
    if (nc && nc.available && recs.length) {
      const fresh = recs.filter(r => r.freshness === "recent_issue_time" && !r.expired_by_validity_time && r.issue_time_local);
      const labels = fresh.flatMap(r => (r.categories || []).filter(c => c.category_number !== 1).map(c => c.label));
      if (labels.length) bits.push(t("official.nowcast") + ": " + [...new Set(labels)].join(" · ") + ".");
    }
    const a = $("imdAlert");
    a.hidden = !bits.length; a.textContent = bits.join(" ");
  }

  function fillWards() {
    const sel = $("ward"), old = sel.value;
    sel.replaceChildren(new Option(t("area.choose"), ""));
    const sorted = state.wards.slice().sort((a, b) => String(a.name).localeCompare(String(b.name)));
    sorted.forEach(w => sel.append(new Option(w.name, String(w.wardnum))));
    if ([...sel.options].some(o => o.value === old)) sel.value = old;
    const dl = $("areaSearchList");
    if (dl) dl.replaceChildren(...sorted.map(w => { const o = document.createElement("option"); o.value = w.name; o.dataset.ward = String(w.wardnum); return o; }));
  }

  function searchArea() {
    const input = $("areaSearch"), q = input.value.trim().toLowerCase();
    if (!q) return;
    const match = state.wards.find(w => String(w.name).toLowerCase() === q)
      || state.wards.find(w => String(w.name).toLowerCase().includes(q));
    if (match) { selectWard(String(match.wardnum), {zoom: true, scroll: true}); input.blur(); }
    else { $("wardPanel").replaceChildren(el("p", t("search.noMatch"), "hint")); }
  }

  function setRefreshLabel() {
    const btn = $("refreshBtn");
    $("refreshLabel").textContent = btn.disabled ? t("btn.refreshing") : t("btn.refresh");
  }

  async function refresh() {
    const btn = $("refreshBtn"); btn.disabled = true; setRefreshLabel();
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
    } finally { btn.disabled = false; setRefreshLabel(); }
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

  const agoText = m => m < 1 ? t("ago.now") : m < 60 ? m + " " + t("ago.min") : Math.floor(m / 60) + " " + t("ago.hour");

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
    if (!MAP.shape) return say(t("locate.mapLoading"));
    if (!navigator.geolocation) return say(t("locate.noGeolocation"));
    say(t("locate.finding"));
    navigator.geolocation.getCurrentPosition(pos => {
      const lon = pos.coords.longitude, lat = pos.coords.latitude, id = wardAt(lon, lat);
      const q = MAP.proj(lon, lat), mg = $("meG");
      mg.style.display = ""; mg.querySelectorAll("circle").forEach(c => { c.setAttribute("cx", q[0].toFixed(1)); c.setAttribute("cy", q[1].toFixed(1)); });
      if (id) selectWard(id, {zoom: true, scroll: true}); else { selectWard(null); say(t("locate.outsidePune")); }
    }, () => say(t("locate.notShared")), {enableHighAccuracy: false, timeout: 10000, maximumAge: 300000});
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
    $("legCap").textContent = learned ? t("legend.learned") : (MAP.replay ? t("legend.replay") : t("legend.now"));
    $("legLow").textContent = learned ? t("legend.rarely") : t("legend.lower"); $("legHigh").textContent = learned ? t("legend.often") : t("legend.higher");
    document.querySelectorAll("#labelsG text").forEach(t => { const r = sc[t.dataset.id]; const n = r ? r.n : ""; t.textContent = n.length > 18 ? n.slice(0, 17) + "…" : n; });
  }

  function renderPanel() {
    const panel = $("wardPanel"), id = MAP.sel, r = id && MAP.scores ? MAP.scores[id] : null;
    panel.replaceChildren();
    if (!r) { panel.append(el("p", t("area.hint"), "hint")); return; }
    panel.append(el("h3", r.n)); panel.lastChild.style.marginTop = "14px";
    const dl = el("dl", undefined, "facts"); dl.style.borderTop = "0"; dl.style.marginTop = "4px"; dl.style.paddingTop = "0";
    const add = (k, v) => { dl.append(el("dt", k), el("dd", v)); };
    add(MAP.replay ? t("area.riskThatDay") : t("area.riskToday"), levelWord(r.l, r.s));
    add(t("area.rainNext24"), r.f24 === null || r.f24 === undefined ? "-" : rainWord(r.f24) + " (" + r.f24.toFixed(1) + " mm)");
    add(t("area.pastReports"), proneWord(r.li));
    const rpt = REP.wards[id], rn = REP.rain[id];
    if (!state.replay && (rpt || rn)) {
      const n = (rpt ? rpt.count : 0) + (rn ? rn.count : 0);
      add(t("area.residentReports"), n + " " + (n === 1 ? t("area.report1") : t("area.reportMany")));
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
    $("repText").textContent = state.replay ? t("rep.hiddenInExample")
      : (n + m) === 0 ? t("rep.none")
      : (n ? n + " " + (n === 1 ? t("rep.flood1") : t("rep.floodMany")) : "") + (n && m ? " " + t("rep.and") + " " : "") + (m ? m + " " + (m === 1 ? t("rep.rain1") : t("rep.rainMany")) : "") + " " + t("rep.fromResidents");
    const a = $("repLink");
    if (REP.bot && REP.bot.link) { a.href = REP.bot.link; a.hidden = false; } else a.hidden = true;
  }

  function renderObs() {
    const card = $("obsCard"), list = OBS.stations;
    if (!list.length || state.replay) { card.hidden = true; return; }
    card.hidden = false;
    $("obsRows").replaceChildren(...list.flatMap(s => [el("dt", s.station), el("dd", s.mm.toFixed(1) + " mm")]));
    const newest = list.reduce((m, s) => Math.min(m, s.minutes_ago), 1e9);
    $("obsNote").textContent = t("obs.note") + " " + (OBS.source || t("obs.defaultSource")) + ", " + t("obs.updated") + " " + agoText(newest) + ".";
  }

  function setMapNote() {
    $("mapNote").textContent = MAP.mode === "learned"
      ? t("map.note.learned")
      : t("map.note.now");
  }

  async function toggleLoop() {
    const img = $("swImg"), btn = $("swLoopBtn"), note = $("swLoopNote");
    if (img.dataset.mode === "loop") { img.dataset.mode = "map"; img.src = "/storm/map?" + Date.now(); btn.textContent = "\u25B6 " + t("sat.playLoop"); note.textContent = ""; return; }
    note.textContent = t("loop.loading");
    try {
      const s = await getJson("/storm/loop/status");
      if (s.frames < 4) { note.textContent = t("loop.preparing"); return; }
      img.dataset.mode = "loop"; img.src = "/storm/loop?" + Date.now(); btn.textContent = "\u25A0 " + t("loop.showLatest");
      note.textContent = t("loop.last3h");
    } catch (e) { note.textContent = t("loop.unavailable"); }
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
    if (!SW.available) { $("swTitle").textContent = t("sat.unavailable"); img.style.display = "none"; $("swNote").textContent = ""; $("swCaptureTime").textContent = ""; return; }
    $("swTitle").textContent = SW.level === "CLEAR" ? t("sat.noColdCloud") : t("sat.coldCloudNearby");
    img.style.display = "block"; img.style.cursor = "zoom-in"; img.onclick = () => window.open("/storm/map", "_blank");
    if (img.dataset.mode !== "loop" && !img.dataset.loaded) { img.src = "/storm/map?" + Date.now(); img.dataset.loaded = "1"; }
    $("swCaptureTime").textContent = SW.slot ? t("sat.captured") + " " + SW.slot.replace(/^\d{4}-\d{2}-\d{2} /, "") : "";
    $("swNote").textContent = t("sat.note");
  }

  function toggleSat() {
    const body = $("swBody"), open = body.hidden;
    body.hidden = !open;
    $("swToggle").setAttribute("aria-expanded", String(open));
    $("swChevron").textContent = open ? "\u25B4" : "\u25BE";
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
    $("swToggle").addEventListener("click", toggleSat);
    $("legToggle").addEventListener("click", toggleLegend);
    $("areaSearch").addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); searchArea(); } });
    $("areaSearch").addEventListener("change", searchArea);
    $("langEn").addEventListener("click", () => setLang("en"));
    $("langMr").addEventListener("click", () => setLang("mr"));
    setInterval(() => { if (!state.replay && !document.hidden) refresh().catch(() => {}); }, 600000);
    setInterval(() => { if (!state.replay && !document.hidden) loadStormWatch(); }, 600000);
    setInterval(() => { if (!state.replay && !document.hidden) loadReports(); }, 60000);
    setupMap(); setMapNote(); loadEvents();
    try { const saved = localStorage.getItem("puneRainwatchLang"); if (saved === "mr") LANG.cur = "mr"; } catch (e) {}
    applyLang(); loadStormWatch();
    refresh().catch(() => { render(); });
  }
  init();

})();
</script>
</body>
</html>

"""
