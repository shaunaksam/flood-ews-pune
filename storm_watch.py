"""Experimental Himawari-9 Band 13 cloud-top monitoring endpoint.

Uses Satpy's AHI HSD reader for HSD decoding, brightness-temperature
calibration and geostationary navigation. It does not infer storm motion
or issue official warnings.
"""

import bz2
import logging
import re
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import boto3
import numpy as np
from botocore import UNSIGNED
from botocore.config import Config
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from satpy import Scene


router = APIRouter()

BUCKET = "noaa-himawari9"
BAND_PREFIX = "AHI-L1b-FLDK"
CACHE_TTL_SECONDS = 600
SLOT_INTERVAL_MINUTES = 10
MAX_AGE_MINUTES = 90
EXPECTED_SEGMENTS = 10

# Boxes are (minimum, maximum) in degrees and match the boxes drawn on /storm/map.
# The Pune box covers the city area. The Ghats box covers the Western Ghats
# catchments just west of Pune. The two boxes do not overlap.
PUNE_LON = (73.55, 74.30)
PUNE_LAT = (18.20, 18.80)
UPSTREAM_LON = (73.15, 73.55)
UPSTREAM_LAT = (18.10, 18.90)

COLD_THRESH_K = 223.0
WARN_FRAC = 0.03
REGION_LON = (70.0, 78.0)
REGION_LAT = (14.0, 22.0)
REGION_WARN_FRAC = 0.25
TREND_STEP = 0.01

logger = logging.getLogger("flood_ews.himawari")

_cache = {"t": 0.0, "v": None}
_history = []
_s3 = None
_SEGMENT_RE = re.compile(r"_S(?P<segment>\d{2})(?P<total>\d{2})\.DAT\.bz2$", re.IGNORECASE)


def _client():
    global _s3
    if _s3 is None:
        _s3 = boto3.client("s3", region_name="us-east-1", config=Config(signature_version=UNSIGNED))
    return _s3


def _list_band13(slot: datetime) -> list[str]:
    prefix = slot.strftime(f"{BAND_PREFIX}/%Y/%m/%d/%H%M/")
    paginator = _client().get_paginator("list_objects_v2")
    keys = []
    for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            if "_B13_FLDK_R20_" in key and key.upper().endswith(".DAT.BZ2"):
                keys.append(key)

    def segment_number(key: str) -> int:
        match = _SEGMENT_RE.search(key)
        return int(match.group("segment")) if match else 999

    return sorted(keys, key=segment_number)


def _latest_slot(max_age_min: int = MAX_AGE_MINUTES):
    now = datetime.now(timezone.utc)
    rounded_now = now.replace(
        minute=(now.minute // SLOT_INTERVAL_MINUTES) * SLOT_INTERVAL_MINUTES,
        second=0,
        microsecond=0,
    )
    for delta in range(0, max_age_min + 1, SLOT_INTERVAL_MINUTES):
        slot = rounded_now - timedelta(minutes=delta)
        files = _list_band13(slot)
        logger.info("Checking %s | Band 13 full-disk segments: %d", slot.isoformat(), len(files))
        if len(files) == EXPECTED_SEGMENTS:
            return slot, files
        if files:
            logger.warning("Ignoring incomplete Himawari slot %s: found %d/%d segments", slot.isoformat(), len(files), EXPECTED_SEGMENTS)
    return None, []


def _download_segment_to_file(key: str, work_dir: Path) -> Path:
    filename = Path(key).name
    if not filename.lower().endswith(".dat.bz2"):
        raise ValueError(f"Unexpected Himawari object name: {filename}")
    output_path = work_dir / filename[:-4]
    if output_path.exists() and output_path.stat().st_size > 0:
        return output_path
    response = _client().get_object(Bucket=BUCKET, Key=key)
    body = response["Body"]
    try:
        compressed = body.read()
    finally:
        body.close()
    raw = bz2.decompress(compressed)
    if not raw:
        raise ValueError(f"Downloaded empty HSD segment: {key}")
    output_path.write_bytes(raw)
    logger.info("Downloaded %s (%d decompressed bytes)", filename, len(raw))
    return output_path


def _finite_stats(data: np.ndarray, label: str) -> dict:
    values = np.asarray(data, dtype=np.float32)
    valid = values[np.isfinite(values)]
    if valid.size == 0:
        raise ValueError(f"No valid brightness-temperature pixels in {label} crop")
    return {
        "valid_pixels": int(valid.size),
        "cold_fraction": float(np.mean(valid < COLD_THRESH_K)),
        "minimum_k": float(np.min(valid)),
    }


def _trend(slot: datetime, upstream_frac: float) -> dict:
    """Compare the Ghats cold-cloud fraction with a reading 30 to 90 minutes earlier."""
    if not _history or _history[-1]["slot"] != slot:
        _history.append({"slot": slot, "up": upstream_frac})
        del _history[:-12]
    older = [h for h in _history if timedelta(minutes=30) <= slot - h["slot"] <= timedelta(minutes=90)]
    if not older:
        return {"label": "unknown", "minutes": None, "ghats_change": None}
    base = older[-1]
    change = upstream_frac - base["up"]
    label = "rising" if change >= TREND_STEP else "falling" if change <= -TREND_STEP else "steady"
    return {"label": label, "minutes": int((slot - base["slot"]).total_seconds() // 60), "ghats_change": round(change, 4)}


def _analyse(slot: datetime, files: list[str]) -> dict:
    if len(files) != EXPECTED_SEGMENTS:
        raise ValueError(f"Expected {EXPECTED_SEGMENTS} full-disk segments, received {len(files)}")

    with tempfile.TemporaryDirectory(prefix="himawari_", dir="/tmp") as temp_dir:
        work_dir = Path(temp_dir)
        local_files = [str(_download_segment_to_file(key, work_dir)) for key in files]

        logger.info("Opening %d HSD segments using Satpy ahi_hsd", len(local_files))
        scene = Scene(filenames=local_files, reader="ahi_hsd")
        scene.load(["B13"], calibration="brightness_temperature")

        if "B13" not in scene:
            raise RuntimeError("Satpy did not load the B13 dataset")

        b13 = scene["B13"]
        calibration = b13.attrs.get("calibration")
        units = str(b13.attrs.get("units", "")).strip().lower()
        logger.info("Satpy B13 loaded | calibration=%s | units=%s | dims=%s | shape=%s", calibration, units, b13.dims, b13.shape)

        if calibration != "brightness_temperature":
            raise RuntimeError(f"Expected brightness_temperature calibration, got {calibration!r}")
        if units not in {"k", "kelvin"}:
            raise RuntimeError(f"Expected Kelvin units, got {units!r}")

        regional_scene = scene.crop(ll_bbox=(UPSTREAM_LON[0], UPSTREAM_LAT[0], UPSTREAM_LON[1], UPSTREAM_LAT[1]))
        pune_scene = scene.crop(ll_bbox=(PUNE_LON[0], PUNE_LAT[0], PUNE_LON[1], PUNE_LAT[1]))
        region_scene = scene.crop(ll_bbox=(REGION_LON[0], REGION_LAT[0], REGION_LON[1], REGION_LAT[1]))

        if "B13" not in regional_scene or "B13" not in pune_scene or "B13" not in region_scene:
            raise RuntimeError("Satpy returned an empty geographic crop")

        regional_data = np.asarray(regional_scene["B13"].compute().values)
        pune_data = np.asarray(pune_scene["B13"].compute().values)
        region_data = np.asarray(region_scene["B13"].compute().values)

    regional_stats = _finite_stats(regional_data, "Ghats")
    pune_stats = _finite_stats(pune_data, "Pune")
    region_stats = _finite_stats(region_data, "wider region")

    regional_watch = regional_stats["cold_fraction"] >= WARN_FRAC or region_stats["cold_fraction"] >= REGION_WARN_FRAC
    pune_active = pune_stats["cold_fraction"] >= WARN_FRAC

    if pune_active:
        level = "ACTIVE"
    elif regional_watch:
        level = "WATCH"
    else:
        level = "CLEAR"

    trend = _trend(slot, regional_stats["cold_fraction"])

    return {
        "slot_utc": slot.strftime("%Y-%m-%dT%H:%M"),
        "slot_ist": (slot + timedelta(hours=5, minutes=30)).strftime("%Y-%m-%d %H:%M IST"),
        "level": level,
        "watch": regional_watch,
        "upstream_cold_frac": round(regional_stats["cold_fraction"], 4),
        "pune_cold_frac": round(pune_stats["cold_fraction"], 4),
        "region_cold_frac": round(region_stats["cold_fraction"], 4),
        "upstream_min_bt_K": round(regional_stats["minimum_k"], 1),
        "pune_min_bt_K": round(pune_stats["minimum_k"], 1),
        "upstream_valid_pixels": regional_stats["valid_pixels"],
        "pune_valid_pixels": pune_stats["valid_pixels"],
        "threshold_K": COLD_THRESH_K,
        "threshold_frac": WARN_FRAC,
        "trend": trend,
        "boxes": {
            "pune": [PUNE_LON[0], PUNE_LAT[0], PUNE_LON[1], PUNE_LAT[1]],
            "ghats_catchments": [UPSTREAM_LON[0], UPSTREAM_LAT[0], UPSTREAM_LON[1], UPSTREAM_LAT[1]],
        },
        "note": (
            "Experimental Himawari-9 infrared snapshot. Fractions are the share of pixels colder than -50 C. "
            "WATCH means deep cold cloud over the Ghats catchments or across the wider region; ACTIVE means it is over Pune. "
            "In a 104-day test, alerts like this were wrong about two times in three, so cold cloud does not mean rain is confirmed. "
            "Not an official warning."
        ),
    }


def _unavailable(message: str) -> dict:
    return {"available": False, "reason": message}


@router.get("/storm/watch")
def storm_watch():
    now = time.monotonic()
    cached = _cache["v"]
    if cached is not None and now - _cache["t"] < CACHE_TTL_SECONDS:
        return JSONResponse(content=cached, headers={"Cache-Control": "no-store"})

    try:
        slot, files = _latest_slot()
        if slot is None or not files:
            result = _unavailable("No complete recent Himawari Band 13 slot found.")
        else:
            analysis = _analyse(slot, files)
            result = {"available": True, **analysis}

        _cache["t"] = now
        _cache["v"] = result
        return JSONResponse(content=result, headers={"Cache-Control": "no-store"})

    except Exception as exc:
        logger.exception("Himawari processing failed: %s", exc)
        result = _unavailable(f"Satellite processing failed: {type(exc).__name__}")
        return JSONResponse(content=result, headers={"Cache-Control": "no-store"})
