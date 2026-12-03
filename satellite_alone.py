import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent
import sys
_path = ROOT / "state" / "storm_features.json"
if not _path.exists():
    _path = ROOT / "storm_features.json"
raw = json.loads(_path.read_text())
if not raw.get("complete", True) and "--force" not in sys.argv:
    print(f"The satellite job is not finished yet ({raw.get('done')} of {raw.get('total')} days). Wait until it is, or add --force to use what exists.")
    raise SystemExit
sat = pd.DataFrame(raw["rows"])
sat = sat[sat["pune_cold_frac"].notna()].copy()
sat["date"] = pd.to_datetime(sat["date"])
s = raw["sampling"]
mr = pd.read_csv(ROOT / "data" / "processed" / "maharain_circle_daily.csv", parse_dates=["date"])
tal = mr["taluka"].astype(str).str.lower()
truth = mr[tal.str.contains("pune city|haveli")].groupby("date")["rain_mm"].mean().rename("g_mean").reset_index()
d = sat.merge(truth, on="date")
n_wet, n_other = int((d["stratum"] == "wet").sum()), int((d["stratum"] == "other").sum())
w_other = s["other_days_total"] / max(1, n_other)
d["w"] = np.where(d["stratum"] == "wet", 1.0, w_other)
print(f"Days present: {n_wet} wet (planned {s['wet_days']}) and {n_other} quiet (planned {s['other_days_sampled']}). Each quiet day counts x{w_other:.1f}.")
if n_other < 0.7 * s["other_days_sampled"]:
    print("WARNING: many quiet days are missing, so quiet-day results are less reliable. Check the notes in storm_features.json.\n")
y = (d["g_mean"] >= 20).astype(int).to_numpy()
w = d["w"].to_numpy()
print(f"{len(d)} days, {int(y.sum())} heavy-rain days (gauge average 20 mm or more).\n")
cols = [c for c in ["pune_cold_frac", "pune_cold_223", "pune_cold_213", "ghats_cold_frac", "ghats_cold_223", "ghats_cold_213", "region_cold_frac", "region_cold_233", "region_cold_223", "region_cold_213", "cold_depth"] if c in d.columns]
rows = []
for c in cols:
    rows.append({"measure": c, "AUC alone": round(roc_auc_score(y, d[c], sample_weight=w), 3), "avg heavy days": round(float(np.average(d[c][y == 1])), 3), "avg other days": round(float(np.average(d[c][y == 0], weights=w[y == 0])), 3)})
print(pd.DataFrame(rows).to_string(index=False))
print("\nIf an alert fired whenever the measure reached the level shown (quiet days re-weighted):")
out = []
for c in cols:
    if c in ("cold_depth",):
        continue
    for cut in (0.03, 0.10, 0.25, 0.50):
        pred = (d[c] >= cut).to_numpy()
        tp = w[pred & (y == 1)].sum(); fp = w[pred & (y == 0)].sum(); fn = w[~pred & (y == 1)].sum()
        out.append({"measure": c, "fires at": f">= {int(cut*100)}%", "fires on % of all days": round(100 * np.average(pred, weights=w)), "heavy days caught %": round(100 * tp / (tp + fn)) if tp + fn else 0,
                    "false alarms %": round(100 * fp / (tp + fp)) if tp + fp else 0, "CSI": round(float(tp / (tp + fp + fn)), 2) if tp + fp + fn else 0})
r = pd.DataFrame(out)
print(r.sort_values("CSI", ascending=False).head(12).to_string(index=False))
