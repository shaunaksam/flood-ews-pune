import bz2
import gc
import json
import logging
import math
import re
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path

import numpy as np
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, Response
from PIL import Image, ImageDraw, ImageFont

router = APIRouter()
log = logging.getLogger("storm_image")
ROOT = Path(__file__).resolve().parent
WARDS = ROOT / "data" / "raw" / "pune_wards.geojson"
OVERLAY = ROOT / "data" / "raw" / "storm_overlay.json"
MAHARAIN = ROOT / "data" / "processed" / "maharain_circle_daily.csv"
STATE_DIR = ROOT / "state"
CAL_FILE = STATE_DIR / "storm_features.json"
EVENT_FILE = STATE_DIR / "storm_event_last.json"
RESAMPLE_CACHE = Path("/tmp/storm_resample_cache")
BUCKET = "noaa-himawari9"
BAND = "B13"
SEGMENTS = 10
MAX_AGE_MIN = 90

BOUNDS = (68.0, 12.0, 80.0, 24.0)
STEP = 0.04
INSET = (73.35, 18.15, 74.35, 18.90)
PUNE_BOX = (73.55, 18.20, 74.30, 18.80)
GHATS_BOX = (73.15, 18.10, 73.55, 18.90)
REGION_BOX = (70.0, 14.0, 78.0, 22.0)
PUNE = (73.86, 18.52)
CITIES = {"Pune": PUNE, "Mumbai": (72.88, 19.08), "Nashik": (73.79, 20.00), "Kolhapur": (74.24, 16.70), "Goa": (73.83, 15.49)}
COLD_K = 243.0
SEGMENT_SUBSET = (3, 4)
SIZE = 900

_SEG = re.compile(r"_S(?P<n>\d{2})(?P<t>\d{2})\.DAT\.BZ2$", re.IGNORECASE)
_s3 = None
_lock = threading.Lock()
_load_lock = threading.Lock()
_cache = {"t": 0.0, "png": None}
_store = {"slots": {}, "gif": None, "gif_key": None, "worker": None, "err": None, "motion": None}
LOOP_FRAMES = 18
_overlay = {"loaded": False, "data": None}

_STOPS_K = np.array([190, 203, 213, 223, 233, 243, 253, 273, 290, 320], dtype=np.float32)
_STOPS_RGB = np.array([(200, 0, 200), (230, 0, 0), (255, 140, 0), (255, 235, 0), (0, 220, 90), (0, 200, 255), (215, 215, 215), (150, 150, 150), (80, 80, 80), (20, 20, 20)], dtype=np.float32)


def _client():
    global _s3
    if _s3 is None:
        import boto3
        from botocore import UNSIGNED
        from botocore.config import Config
        _s3 = boto3.client("s3", region_name="us-east-1", config=Config(signature_version=UNSIGNED))
    return _s3


def files_for_slot(slot):
    prefix = slot.strftime("AHI-L1b-FLDK/%Y/%m/%d/%H%M/")
    found = {}
    for page in _client().get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            if "_B13_FLDK_R20_" not in key.upper() or not key.upper().endswith(".DAT.BZ2"):
                continue
            m = _SEG.search(key)
            if m and int(m.group("t")) == SEGMENTS and 1 <= int(m.group("n")) <= SEGMENTS:
                found.setdefault(int(m.group("n")), []).append(key)
    if all(len(found.get(i, [])) == 1 for i in range(1, SEGMENTS + 1)):
        return [found[i][0] for i in range(1, SEGMENTS + 1)]
    return []


def _find_slot_and_files():
    now = datetime.now(timezone.utc)
    base = now.replace(minute=(now.minute // 10) * 10, second=0, microsecond=0)
    for delta in range(0, MAX_AGE_MIN + 1, 10):
        slot = base - timedelta(minutes=delta)
        files = files_for_slot(slot)
        if files:
            return slot, files
    return None, []


def _fetch_segment(key, tmp):
    target = Path(tmp) / Path(key).name[:-4]
    body = _client().get_object(Bucket=BUCKET, Key=key)["Body"]
    try:
        target.write_bytes(bz2.decompress(body.read()))
    finally:
        body.close()
    return str(target)


def _load_region(files):
    from concurrent.futures import ThreadPoolExecutor
    from pyresample.geometry import AreaDefinition
    from satpy import Scene
    west, south, east, north = BOUNDS
    width, height = int(round((east - west) / STEP)), int(round((north - south) / STEP))
    area = AreaDefinition(area_id="storm_map", description="B13 regional", proj_id="EPSG:4326", projection="EPSG:4326", width=width, height=height, area_extent=(west, south, east, north))
    with _load_lock, tempfile.TemporaryDirectory(prefix="himawari_", dir="/tmp") as tmp:
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=5) as pool:
            paths = list(pool.map(lambda k: _fetch_segment(k, tmp), files))
        t1 = time.time()
        scene = Scene(filenames=paths, reader="ahi_hsd")
        scene.load([BAND], calibration="brightness_temperature")
        try:
            scene = scene.crop(ll_bbox=(west - 0.6, south - 0.6, east + 0.6, north + 0.6))
        except Exception:
            log.warning("crop failed, resampling the full disk")
        t2 = time.time()
        RESAMPLE_CACHE.mkdir(parents=True, exist_ok=True)
        out = scene.resample(area, resampler="nearest", cache_dir=str(RESAMPLE_CACHE))
        arr = np.asarray(out[BAND].compute().values, dtype=np.float32)
        del out, scene
        gc.collect()
        t3 = time.time()
        _store["timing"] = {"download_s": round(t1 - t0, 1), "read_crop_s": round(t2 - t1, 1), "resample_s": round(t3 - t2, 1)}
        log.info("storm slot timing %s", _store["timing"])
        return arr


def load_bt(files):
    """Load only the two full-disk segments that cover 12N to 24N; fall back to all ten if that looks wrong."""
    try:
        arr = _load_region([files[i - 1] for i in SEGMENT_SUBSET])
        valid = float(np.isfinite(arr).mean())
        if valid >= 0.9:
            return arr
        log.warning("segment subset gave only %.0f%% valid pixels; using all segments", valid * 100)
    except Exception:
        log.exception("segment subset failed; using all segments")
    return _load_region(files)


def _colorize(bt):
    flat = np.nan_to_num(bt, nan=320.0)
    return np.stack([np.interp(flat, _STOPS_K, _STOPS_RGB[:, c]) for c in range(3)], axis=-1).astype(np.uint8)


def _font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _px(lon, lat, bounds, w, h):
    west, south, east, north = bounds
    return (lon - west) / (east - west) * w, (north - lat) / (north - south) * h


def _rings(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    if geom["type"] == "MultiPolygon":
        return [p[0] for p in geom["coordinates"]]
    return []


def _load_overlay():
    if not _overlay["loaded"]:
        _overlay["loaded"] = True
        try:
            _overlay["data"] = json.loads(OVERLAY.read_text(encoding="utf-8"))
        except Exception:
            _overlay["data"] = None
    return _overlay["data"]


def _grid():
    west, south, east, north = BOUNDS
    n_lon, n_lat = int(round((east - west) / STEP)), int(round((north - south) / STEP))
    lon = west + (np.arange(n_lon) + 0.5) * STEP
    lat = north - (np.arange(n_lat) + 0.5) * STEP
    return np.meshgrid(lon, lat)


def box_stats(bt, box):
    west, south, east, north = BOUNDS
    c0, c1 = int(round((box[0] - west) / STEP)), int(round((box[2] - west) / STEP))
    r0, r1 = int(round((north - box[3]) / STEP)), int(round((north - box[1]) / STEP))
    sub = bt[r0:r1, c0:c1]
    v = sub[np.isfinite(sub)]
    if v.size == 0:
        return {"valid": 0, "cold_frac": None, "cold_233": None, "cold_223": None, "cold_213": None, "min_k": None}
    return {"valid": int(v.size), "cold_frac": round(float(np.mean(v < COLD_K)), 4), "cold_233": round(float(np.mean(v < 233.0)), 4),
            "cold_223": round(float(np.mean(v < 223.0)), 4), "cold_213": round(float(np.mean(v < 213.0)), 4), "min_k": round(float(v.min()), 1)}


def radius_stats(bt, km=150):
    lon, lat = _grid()
    dx = (lon - PUNE[0]) * 111.32 * math.cos(math.radians(PUNE[1]))
    dy = (lat - PUNE[1]) * 110.57
    mask = (np.hypot(dx, dy) <= km) & np.isfinite(bt)
    if not mask.any():
        return {"cold_pixels": None, "min_k": None}
    v = bt[mask]
    return {"cold_pixels": int((v < COLD_K).sum()), "min_k": round(float(v.min()), 1)}


def render_map(bt, slot_ist, wards_path=WARDS):
    west, south, east, north = BOUNDS
    img = Image.fromarray(_colorize(bt), "RGB").resize((SIZE, SIZE), Image.BICUBIC)
    d = ImageDraw.Draw(img)
    f_s, f_m = _font(18), _font(23)
    ov = _load_overlay()
    if ov:
        for line in ov.get("borders", []):
            d.line([_px(p[0], p[1], BOUNDS, SIZE, SIZE) for p in line], fill=(255, 205, 120), width=1)
        for line in ov.get("coast", []):
            d.line([_px(p[0], p[1], BOUNDS, SIZE, SIZE) for p in line], fill=(255, 255, 255), width=2)
    for lon in range(int(west), int(east) + 1, 2):
        x, _ = _px(lon, south, BOUNDS, SIZE, SIZE)
        d.line([(x, 0), (x, SIZE)], fill=(120, 120, 120), width=1)
        d.text((x + 3, SIZE - 22), f"{lon}E", fill=(255, 255, 255), font=f_s, stroke_width=2, stroke_fill=(0, 0, 0))
    for lat in range(int(south), int(north) + 1, 2):
        _, y = _px(west, lat, BOUNDS, SIZE, SIZE)
        d.line([(0, y), (SIZE, y)], fill=(120, 120, 120), width=1)
        d.text((4, y + 2), f"{lat}N", fill=(255, 255, 255), font=f_s, stroke_width=2, stroke_fill=(0, 0, 0))
    for label, (lon, lat) in (("Arabian Sea", (69.0, 17.0)), ("Maharashtra", (75.4, 20.6))):
        x, y = _px(lon, lat, BOUNDS, SIZE, SIZE)
        d.text((x, y), label, fill=(190, 220, 255), font=f_m, stroke_width=2, stroke_fill=(0, 0, 0))
    for box, col in ((GHATS_BOX, (0, 255, 255)), (PUNE_BOX, (255, 235, 0))):
        x0, y0 = _px(box[0], box[3], BOUNDS, SIZE, SIZE)
        x1, y1 = _px(box[2], box[1], BOUNDS, SIZE, SIZE)
        d.rectangle([x0, y0, x1, y1], outline=col, width=2)
    gx, gy = _px(GHATS_BOX[0] - 0.05, GHATS_BOX[1] - 0.05, BOUNDS, SIZE, SIZE)
    d.text((gx - 150, gy + 4), "Ghats catchments", fill=(0, 255, 255), font=f_s, stroke_width=2, stroke_fill=(0, 0, 0))
    for name, (lon, lat) in CITIES.items():
        x, y = _px(lon, lat, BOUNDS, SIZE, SIZE)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255), outline=(0, 0, 0))
        d.text((x + 9, y - 11), name, fill=(255, 255, 255), font=f_s, stroke_width=2, stroke_fill=(0, 0, 0))

    iw = int(SIZE * 0.40)
    ih = int(iw * (INSET[3] - INSET[1]) / (INSET[2] - INSET[0]))
    c0, c1 = int((INSET[0] - west) / STEP), int((INSET[2] - west) / STEP)
    r0, r1 = int((north - INSET[3]) / STEP), int((north - INSET[1]) / STEP)
    crop = Image.fromarray(_colorize(bt[r0:r1, c0:c1]), "RGB").resize((iw, ih), Image.BICUBIC)
    cd = ImageDraw.Draw(crop)
    try:
        for feat in json.loads(Path(wards_path).read_text(encoding="utf-8")).get("features", []):
            for ring in _rings(feat.get("geometry") or {}):
                pts = [_px(p[0], p[1], INSET, iw, ih) for p in ring]
                cd.line(pts + pts[:1], fill=(255, 255, 255), width=1)
    except Exception:
        log.warning("ward outlines unavailable")
    px, py = _px(PUNE[0], PUNE[1], INSET, iw, ih)
    cd.ellipse([px - 5, py - 5, px + 5, py + 5], outline=(255, 235, 0), width=2)
    pad = 12
    x_in, y_in = SIZE - iw - pad, SIZE - ih - pad - 28
    d.rectangle([x_in - 3, y_in - 28, x_in + iw + 3, y_in + ih + 3], fill=(0, 0, 0))
    d.text((x_in, y_in - 25), "Pune wards (coarse, ~4 km pixels)", fill=(255, 255, 255), font=f_s)
    img.paste(crop, (x_in, y_in))

    d.rectangle([0, 0, SIZE, 36], fill=(0, 0, 0))
    d.text((10, 5), f"Himawari-9 infrared B13   {slot_ist}", fill=(255, 255, 255), font=f_m)
    bx, by, bw, bh = 12, SIZE - 66, 280, 18
    bar = _colorize(np.tile(np.linspace(300, 190, bw).astype(np.float32), (bh, 1)))
    d.rectangle([bx - 4, by - 24, bx + bw + 4, by + bh + 26], fill=(0, 0, 0))
    img.paste(Image.fromarray(bar, "RGB"), (bx, by))
    d.text((bx, by - 22), "Cloud-top temperature", fill=(255, 255, 255), font=f_s)
    for k, label in ((273, "0C"), (243, "-30C"), (223, "-50C"), (203, "-70C")):
        x = bx + (300 - k) / 110 * bw
        d.line([(x, by + bh), (x, by + bh + 5)], fill=(255, 255, 255))
        d.text((x - 14, by + bh + 5), label, fill=(255, 255, 255), font=f_s)
    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _placeholder(msg):
    img = Image.new("RGB", (SIZE, 300), (35, 35, 35))
    d = ImageDraw.Draw(img)
    d.text((14, 110), "Satellite map unavailable", fill=(200, 200, 200), font=_font(24))
    d.text((14, 155), msg[:80], fill=(150, 150, 150), font=_font(17))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@router.get("/storm/map")
def storm_map():
    _ensure_worker()
    if _store["slots"]:
        newest = max(_store["slots"])
        return Response(content=_store["slots"][newest]["png"], media_type="image/png",
                        headers={"Cache-Control": "no-store", "X-Newest-UTC": newest.strftime("%Y-%m-%dT%H:%M")})
    if _cache["png"]:
        return Response(content=_cache["png"], media_type="image/png", headers={"Cache-Control": "no-store"})
    if not _lock.acquire(timeout=3):
        return Response(content=_placeholder("Satellite loop is starting, try again in a minute"), media_type="image/png", headers={"Cache-Control": "no-store"})
    try:
        slot, files = _find_slot_and_files()
        if slot is None:
            raise ValueError("no complete Himawari slot found")
        png = render_map(load_bt(files), (slot + timedelta(hours=5, minutes=30)).strftime("%d %b %Y %H:%M IST"))
        _cache.update({"t": time.monotonic(), "png": png})
        return Response(content=png, media_type="image/png", headers={"Cache-Control": "no-store"})
    except Exception as exc:
        log.exception("storm map failed")
        return Response(content=_placeholder(f"{type(exc).__name__}: {exc}"), media_type="image/png", headers={"Cache-Control": "no-store"})
    finally:
        _lock.release()


_job = {"running": False, "rows": [], "frames": [], "total": 0, "done": 0, "error": None, "range": ""}


def level_v2(p223, g223, r223):
    if (p223 or 0) >= 0.03:
        return "ACTIVE"
    if (g223 or 0) >= 0.03 or (r223 or 0) >= 0.25:
        return "WATCH"
    return "CLEAR"


def _run_job(slots):
    try:
        for slot in slots:
            ist = (slot + timedelta(hours=5, minutes=30)).strftime("%d %b %H:%M IST")
            row = {"slot_utc": slot.strftime("%Y-%m-%dT%H:%M"), "slot_ist": ist}
            files = files_for_slot(slot)
            if not files:
                row["note"] = "slot incomplete or missing"
                _job["frames"].append(None)
            else:
                bt = load_bt(files)
                p, g, r, reg = box_stats(bt, PUNE_BOX), box_stats(bt, GHATS_BOX), radius_stats(bt), box_stats(bt, REGION_BOX)
                row.update({"pune_cold_frac": p["cold_frac"], "pune_cold_223": p["cold_223"], "pune_cold_213": p["cold_213"], "pune_min_K": p["min_k"],
                            "ghats_cold_frac": g["cold_frac"], "ghats_cold_223": g["cold_223"], "ghats_cold_213": g["cold_213"], "ghats_min_K": g["min_k"],
                            "cold_pixels_within_150km": r["cold_pixels"], "min_K_within_150km": r["min_k"],
                            "region_cold_223": reg["cold_223"], "level_new_rules": level_v2(p["cold_223"], g["cold_223"], reg["cold_223"])})
                _job["frames"].append(render_map(bt, ist))
            _job["rows"].append(row)
            _job["done"] += 1
    except Exception as exc:
        log.exception("storm event job failed")
        _job["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        _job["running"] = False
        try:
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            EVENT_FILE.write_text(json.dumps({"range": _job["range"], "rows": _job["rows"], "error": _job["error"]}))
        except Exception:
            log.warning("could not save event timeline")


@router.get("/storm/event/start")
def storm_event_start(start: str = "2026-11-01T06:00", end: str = "2026-11-02T03:00", step: int = 60):
    if _job["running"]:
        raise HTTPException(status_code=409, detail="A check is already running")
    try:
        t0 = datetime.fromisoformat(start).replace(tzinfo=timezone.utc)
        t1 = datetime.fromisoformat(end).replace(tzinfo=timezone.utc)
    except ValueError:
        raise HTTPException(status_code=422, detail="Use start and end like 2026-11-01T06:00 (UTC)")
    step = max(10, int(step))
    slots, t = [], t0
    while t <= t1 and len(slots) < 60:
        slots.append(t)
        t += timedelta(minutes=step)
    _job.update({"running": True, "rows": [], "frames": [], "total": len(slots), "done": 0, "error": None, "range": f"{start} to {end} UTC, every {step} min"})
    threading.Thread(target=_run_job, args=(slots,), daemon=True).start()
    return {"started": True, "slots": len(slots), "range": _job["range"]}


@router.get("/storm/event/status")
def storm_event_status():
    return JSONResponse({"running": _job["running"], "done": _job["done"], "total": _job["total"], "error": _job["error"], "range": _job["range"], "rows": _job["rows"]})


@router.get("/storm/event/frame")
def storm_event_frame(i: int = 0):
    frames = _job["frames"]
    if i < 0 or i >= len(frames) or frames[i] is None:
        raise HTTPException(status_code=404, detail="No frame")
    return Response(content=frames[i], media_type="image/png")


def _phase_shift(a, b):
    cross = np.fft.fft2(b) * np.conj(np.fft.fft2(a))
    corr = np.fft.ifft2(cross / (np.abs(cross) + 1e-9)).real
    pr, pc = np.unravel_index(int(np.argmax(corr)), corr.shape)
    peak = float(corr[pr, pc])
    if pr > corr.shape[0] // 2:
        pr -= corr.shape[0]
    if pc > corr.shape[1] // 2:
        pc -= corr.shape[1]
    return pr, pc, peak


def estimate_motion(bt_a, bt_b, minutes):
    """Cloud drift between two frames (a older, b newer). Uses deep cold cloud if there is enough, otherwise all cloud."""
    west, south, east, north = BOUNDS
    c0, c1 = int((70.0 - west) / STEP), int((78.0 - west) / STEP)
    r0, r1 = int((north - 22.0) / STEP), int((north - 14.0) / STEP)
    names = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]

    def field(x, cap):
        w = np.nan_to_num(np.asarray(x, dtype=np.float32)[r0:r1, c0:c1], nan=cap)
        return np.clip(w, 190.0, cap)

    for label, cap, need, vmax in (("Deep cloud (colder than -30 C)", 243.0, 150, 90.0), ("Cloud (mostly high cirrus)", 275.0, 300, 150.0)):
        fa, fb = field(bt_a, cap), field(bt_b, cap)
        if min(int((fa < cap - 5).sum()), int((fb < cap - 5).sum())) < need:
            continue
        win = np.outer(np.hanning(fa.shape[0]), np.hanning(fa.shape[1]))
        pr, pc, peak = _phase_shift((fa - fa.mean()) * win, (fb - fb.mean()) * win)
        east_km = pc * STEP * 111.32 * math.cos(math.radians(18.0))
        north_km = -pr * STEP * 110.57
        speed = math.hypot(east_km, north_km) / (minutes / 60.0)
        if peak < 0.12 or speed < 3.0 or speed > vmax:
            continue
        toward = names[int(((math.degrees(math.atan2(east_km, north_km)) + 360.0) % 360.0 + 22.5) // 45) % 8]
        deep = cap == 243.0
        text = (f"{label} is drifting toward the {toward} at about {round(speed)} km/h (last {minutes} min)."
                + ("" if deep else " High cirrus moves with the jet stream and says little about storm clouds, which usually move slower.")
                + " This is regional drift, not a tracked storm.")
        return {"reliable": True, "deep": deep, "peak": round(peak, 3), "speed_kmh": round(speed), "toward": toward, "text": text}
    return {"reliable": False, "peak": 0.0, "text": "Cloud drift: not measurable right now (too little cloud, or the pattern is changing too fast)."}


def _build_gif():
    keys = sorted(_store["slots"])
    if len(keys) < 2:
        return None
    pal = None
    frames = []
    for k in keys:
        img = Image.open(BytesIO(_store["slots"][k]["png"])).convert("RGB").resize((640, 640), Image.LANCZOS)
        if pal is None:
            pal = img.quantize(colors=160, dither=Image.Dither.NONE)
            frames.append(pal)
        else:
            frames.append(img.quantize(palette=pal, dither=Image.Dither.NONE))
    buf = BytesIO()
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:], duration=[350] * (len(frames) - 1) + [1800], loop=0, disposal=2)
    return buf.getvalue()


def _finalize():
    keys = sorted(_store["slots"])
    if keys and _store["gif_key"] != tuple(keys):
        _store["gif"] = _build_gif()
        _store["gif_key"] = tuple(keys)
        if len(keys) >= 4:
            older = keys[len(keys) - 4]
            minutes = int((keys[-1] - older).total_seconds() // 60)
            _store["motion"] = estimate_motion(_store["slots"][older]["bt"].astype(np.float32), _store["slots"][keys[-1]]["bt"].astype(np.float32), max(minutes, 10))


def refresh_store():
    now = datetime.now(timezone.utc)
    base = now.replace(minute=(now.minute // 10) * 10, second=0, microsecond=0)
    window = [base - timedelta(minutes=10 * i) for i in range(LOOP_FRAMES)]
    errors, added = [], 0
    for slot in window:
        if slot in _store["slots"]:
            continue
        try:
            files = files_for_slot(slot)
            if not files:
                continue
            bt = load_bt(files)
            _store["slots"][slot] = {"bt": bt.astype(np.float16), "png": render_map(bt, (slot + timedelta(hours=5, minutes=30)).strftime("%d %b %Y %H:%M IST"))}
            added += 1
            if added == 3 or added % 5 == 0:
                _finalize()
        except Exception as exc:
            log.exception("storm slot %s failed", slot)
            errors.append(f"{slot.strftime('%H:%M')} {type(exc).__name__}")
    for k in sorted(_store["slots"])[:-LOOP_FRAMES]:
        del _store["slots"][k]
    try:
        _finalize()
    except Exception as exc:
        log.exception("storm gif failed")
        errors.append(f"gif {type(exc).__name__}")
    _store["last_refresh"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")
    _store["err"] = "; ".join(errors) if errors else None


def _worker():
    while True:
        try:
            refresh_store()
        except Exception as exc:
            log.exception("storm loop refresh crashed")
            _store["err"] = f"{type(exc).__name__}: {exc}"
        time.sleep(120)


def _ensure_worker():
    t = _store["worker"]
    if t is None or not t.is_alive():
        _store["worker"] = threading.Thread(target=_worker, daemon=True)
        _store["worker"].start()


@router.get("/storm/loop/status")
def storm_loop_status():
    _ensure_worker()
    keys = sorted(_store["slots"])
    return {"frames": len(keys), "target": LOOP_FRAMES, "oldest_utc": keys[0].strftime("%Y-%m-%dT%H:%M") if keys else None,
            "newest_utc": keys[-1].strftime("%Y-%m-%dT%H:%M") if keys else None, "last_refresh_utc": _store.get("last_refresh"),
            "worker_alive": bool(_store["worker"] and _store["worker"].is_alive()), "timing": _store.get("timing"), "motion": _store["motion"], "error": _store["err"]}


@router.get("/storm/loop")
def storm_loop():
    _ensure_worker()
    if _store["gif"] and len(_store["slots"]) >= 4:
        return Response(content=_store["gif"], media_type="image/gif", headers={"Cache-Control": "max-age=120"})
    return Response(content=_placeholder(f"Building loop: {len(_store['slots'])} of {LOOP_FRAMES} frames so far"), media_type="image/png", headers={"Cache-Control": "no-store"})


def sat_features(bt):
    p, g, r, rad = box_stats(bt, PUNE_BOX), box_stats(bt, GHATS_BOX), box_stats(bt, REGION_BOX), radius_stats(bt)
    mk = rad["min_k"] if rad["min_k"] is not None else 300.0
    return {"pune_cold_frac": p["cold_frac"] or 0.0, "ghats_cold_frac": g["cold_frac"] or 0.0, "region_cold_frac": r["cold_frac"] or 0.0,
            "cold_px_150": rad["cold_pixels"] or 0, "cold_depth": max(0.0, COLD_K - mk) / 50.0, "min_k_150": round(float(mk), 1),
            "pune_cold_233": p["cold_233"] or 0.0, "pune_cold_223": p["cold_223"] or 0.0, "pune_cold_213": p["cold_213"] or 0.0,
            "ghats_cold_233": g["cold_233"] or 0.0, "ghats_cold_223": g["cold_223"] or 0.0, "ghats_cold_213": g["cold_213"] or 0.0,
            "region_cold_233": r["cold_233"] or 0.0, "region_cold_223": r["cold_223"] or 0.0, "region_cold_213": r["cold_213"] or 0.0}


def latest_features(max_age_min=40):
    if not _store["slots"]:
        return None
    newest = max(_store["slots"])
    if datetime.now(timezone.utc) - newest > timedelta(minutes=max_age_min):
        return None
    out = sat_features(_store["slots"][newest]["bt"].astype(np.float32))
    out["slot_utc"] = newest.strftime("%Y-%m-%dT%H:%M")
    return out


_cal = {"running": False, "rows": [], "total": 0, "done": 0, "error": None, "sampling": None}


def _pick_days(n_other=60):
    import pandas as pd
    df = pd.read_csv(MAHARAIN, parse_dates=["date"])
    tal = df["taluka"].astype(str).str.lower()
    daily = df[tal.str.contains("pune city|haveli")].groupby("date")["rain_mm"].mean()
    daily = daily[daily.index.month.isin([6, 7, 8, 9])]
    wet = daily[daily >= 10].index.tolist()
    other_all = daily[daily < 10]
    other = other_all.sample(n=min(n_other, len(other_all)), random_state=1).index.tolist()
    return [(d, "wet") for d in wet] + [(d, "other") for d in other], {"wet_days": len(wet), "other_days_total": int(len(other_all)), "other_days_sampled": len(other)}


def _save_cal():
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = CAL_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps({"rows": _cal["rows"], "sampling": _cal["sampling"], "total": _cal["total"], "done": _cal["done"],
                                   "complete": _cal["total"] > 0 and _cal["done"] >= _cal["total"], "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")}))
        tmp.replace(CAL_FILE)
    except Exception:
        log.warning("could not save calibration progress")


def _run_cal(days):
    try:
        for d, stratum in days:
            slot = (d.to_pydatetime() - timedelta(days=1)).replace(hour=3, minute=0, tzinfo=timezone.utc)
            row = {"date": d.strftime("%Y-%m-%d"), "stratum": stratum, "slot_utc": slot.strftime("%Y-%m-%dT%H:%M")}
            try:
                files = files_for_slot(slot)
                if files:
                    row.update(sat_features(load_bt(files)))
                else:
                    row["note"] = "slot missing"
            except Exception as exc:
                row["note"] = f"{type(exc).__name__}"
            _cal["rows"].append(row)
            _cal["done"] += 1
            _save_cal()
    except Exception as exc:
        log.exception("calibration job failed")
        _cal["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        _cal["running"] = False
        _save_cal()


@router.get("/storm/calibrate/start")
def storm_calibrate_start(other_days: int = 60, fresh: int = 0):
    if _cal["running"]:
        raise HTTPException(status_code=409, detail="Already running")
    try:
        days, sampling = _pick_days(other_days)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not read the Maharain file: {type(exc).__name__}")
    kept = []
    if not fresh and CAL_FILE.exists():
        try:
            old = json.loads(CAL_FILE.read_text())
            if old.get("sampling") == sampling:
                kept = [r for r in old.get("rows", []) if "region_cold_223" in r]
        except Exception:
            kept = []
    have = {r["date"] for r in kept}
    todo = [(d, st) for d, st in days if d.strftime("%Y-%m-%d") not in have]
    _cal.update({"running": True, "rows": kept, "total": len(days), "done": len(kept), "error": None, "sampling": sampling})
    threading.Thread(target=_run_cal, args=(todo,), daemon=True).start()
    return {"started": True, "days": len(days), "already_done": len(kept), "remaining": len(todo), **sampling}


@router.get("/storm/calibrate/status")
def storm_calibrate_status():
    return JSONResponse({"running": _cal["running"], "done": _cal["done"], "total": _cal["total"], "error": _cal["error"], "sampling": _cal["sampling"], "rows": _cal["rows"]})
