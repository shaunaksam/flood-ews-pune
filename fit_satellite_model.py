import json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parent
P = ROOT / "data" / "processed"
FEATURES_JSON = ROOT / "storm_features.json"
OM = P / "om_multimodel_daily_features.csv"
MR = P / "maharain_circle_daily.csv"
V3 = ROOT / "models" / "rain_prob_v3_circles.joblib"
OUT = ROOT / "models" / "rain_prob_v4_sat.joblib"
SAT_COLS = ["pune_cold_frac", "ghats_cold_frac", "region_cold_frac", "cold_px_150", "cold_depth"]


def wskill(y, p, w, cut=0.30):
    pred = p >= cut
    tp = w[(pred) & (y == 1)].sum(); fp = w[(pred) & (y == 0)].sum(); fn = w[(~pred) & (y == 1)].sum()
    return (tp / (tp + fn) if tp + fn else np.nan, fp / (tp + fp) if tp + fp else np.nan)


def main():
    import sys
    path = ROOT / "state" / "storm_features.json"
    if not path.exists():
        path = FEATURES_JSON
    raw = json.loads(path.read_text())
    if not raw.get("complete", True) and "--force" not in sys.argv:
        print(f"The satellite job is not finished yet ({raw.get('done')} of {raw.get('total')} days). Wait until it is, or add --force to use what exists.")
        return
    sat = pd.DataFrame(raw["rows"])
    sat = sat[sat.get("pune_cold_frac").notna()].copy()
    sat["date"] = pd.to_datetime(sat["date"])
    s = raw["sampling"]
    v3 = joblib.load(V3)
    om = pd.read_csv(OM, parse_dates=["day"])
    om = om[(om["lead"] == 1) & (om["model"].isin(v3["models_used"]))].copy()
    om["date"] = om["day"] + pd.Timedelta(days=int(v3.get("alignment_shift", 1)))
    fc = om.groupby("date").agg(mean_local=("local", "mean"), mean_west=("west", "mean")).reset_index()
    mr = pd.read_csv(MR, parse_dates=["date"])
    tal = mr["taluka"].astype(str).str.lower()
    truth = mr[tal.str.contains("pune city|haveli")].groupby("date")["rain_mm"].mean().rename("g_mean").reset_index()
    data = sat.merge(fc, on="date").merge(truth, on="date")
    n_other = int((data["stratum"] == "other").sum())
    w_other = s["other_days_total"] / max(1, n_other)
    data["w"] = np.where(data["stratum"] == "wet", 1.0, w_other)
    if n_other < 0.7 * s["other_days_sampled"]:
        print(f"WARNING: only {n_other} of {s['other_days_sampled']} quiet days have data, so the quiet-day results are less reliable.")
    y = (data["g_mean"] >= 20).astype(int).to_numpy()
    w = data["w"].to_numpy()
    print(f"Days with satellite, forecast and gauges: {len(data)} ({int(y.sum())} heavy-rain days). Quiet days are weighted x{w_other:.1f} to undo the sampling.")
    if y.sum() < 8:
        print("Too few heavy-rain days to fit. Run the satellite job with more days.")
        return
    data["lp_local"] = np.log1p(data["mean_local"].clip(lower=0)); data["lp_west"] = np.log1p(data["mean_west"].clip(lower=0)); data["lp_px"] = np.log1p(data["cold_px_150"].clip(lower=0))
    sets = {
        "A forecast only": ["lp_local", "lp_west"],
        "B forecast + regional cold cloud": ["lp_local", "lp_west", "region_cold_frac", "cold_depth"],
        "C forecast + all satellite measures": ["lp_local", "lp_west", "pune_cold_frac", "ghats_cold_frac", "region_cold_frac", "lp_px", "cold_depth"],
    }
    grp = data["date"].dt.strftime("%Y-%m").to_numpy()
    res, oofs = [], {}
    for name, cols in sets.items():
        X = data[cols].to_numpy()
        oof = np.zeros(len(y))
        for tr, te in GroupKFold(n_splits=min(6, len(set(grp)))).split(X, y, grp):
            if len(set(y[tr])) < 2:
                oof[te] = np.average(y[tr], weights=w[tr]); continue
            oof[te] = LogisticRegression(max_iter=3000).fit(X[tr], y[tr], sample_weight=w[tr]).predict_proba(X[te])[:, 1]
        pod, far = wskill(y, oof, w)
        res.append({"inputs": name, "auc": round(roc_auc_score(y, oof, sample_weight=w), 3), "brier": round(float(np.average((oof - y) ** 2, weights=w)), 4),
                    "POD_30": round(pod, 3), "FAR_30": round(far, 3)})
        oofs[name] = oof
    r = pd.DataFrame(res)
    print("\nDoes the satellite help? (each month held out, quiet days re-weighted)")
    print(r.to_string(index=False))
    base = r[r["inputs"].str.startswith("A")].iloc[0]
    best = r[~r["inputs"].str.startswith("A")].sort_values("auc", ascending=False).iloc[0]
    gain = best["auc"] - base["auc"]
    print(f"\nBest satellite version: {best['inputs']}  (AUC {best['auc']} vs {base['auc']}, Brier {best['brier']} vs {base['brier']})")
    if gain >= 0.01 and best["brier"] <= base["brier"] + 0.001:
        cols = sets[best["inputs"]]
        model = LogisticRegression(max_iter=3000).fit(data[cols].to_numpy(), y, sample_weight=w)
        names = {"lp_local": "mean_local", "lp_west": "mean_west", "lp_px": "cold_px_150"}
        feats = [names.get(c, c) for c in cols]
        joblib.dump({"features": feats, "log1p": ["mean_local", "mean_west", "cold_px_150"], "model": model, "trained_days": int(len(data)),
                     "date_range": [str(data["date"].min().date()), str(data["date"].max().date())], "inputs": best["inputs"]}, OUT)
        print("The satellite adds real skill. Saved models/rain_prob_v4_sat.joblib. Copy nothing else: the page picks it up after a restart of the api container.")
        for f, c in zip(feats, model.coef_[0]):
            print(f"  weight {f}: {c:+.2f}")
    else:
        print("The satellite does not clearly improve the forecast on this sample, so nothing was saved. That is a valid result to report.")


if __name__ == "__main__":
    main()
