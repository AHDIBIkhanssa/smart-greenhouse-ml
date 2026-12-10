"""
GreenHouse AI - engine (no Streamlit code here, so it can be tested on its own).

Nothing is trained in the app. It only loads objects produced by the notebooks:
  feature_config.json  -> feature units + tercile boundaries (notebook 02)
  rules_*.csv          -> association rules found with Apriori / FP-Growth
  cluster_config.json, cluster_scaler.pkl, kmeans.pkl, dbscan.pkl,
  cleaned_clustering.csv, kmeans_cluster_profile.csv
                       -> clustering part (K-Means for groups, DBSCAN for unusual days). OPTIONAL:
                          without cluster_config.json the app simply hides the cluster features.
"""
from __future__ import annotations
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"

VAR_NAMES = {"Temp": "temperature", "Humidity": "humidity", "Radiation": "radiation",
             "Moisture": "substrate moisture", "EC": "substrate EC", "Irr": "irrigation"}
LEVELS = ["Low", "Medium", "High"]
IRR_ITEMS = ["Irr_Low", "Irr_Medium", "Irr_High"]


def strength(lift: float) -> str:
    """Labels used in the report: weak < 1.5, moderate 1.5-2, strong >= 2."""
    return "strong" if lift >= 2 else "moderate" if lift >= 1.5 else "weak"


def pretty(item: str) -> str:
    """'Radiation_Low' -> 'low radiation'"""
    var, level = item.split("_")
    return f"{level.lower()} {VAR_NAMES[var]}"


def pretty_set(items) -> str:
    return " + ".join(pretty(i) for i in sorted(items))


def _load_rules(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["ante"] = df["antecedents"].apply(lambda s: frozenset(x.strip() for x in s.split(",")))
    df["cons"] = df["consequents"].apply(lambda s: frozenset(x.strip() for x in s.split(",")))
    df["strength"] = df["lift"].apply(strength)
    return df


def load_resources(data_dir: Path = DATA) -> dict:
    data_dir = Path(data_dir)
    res = {
        "cfg": json.load(open(data_dir / "feature_config.json", encoding="utf-8")),
        "raw": pd.read_csv(data_dir / "daily_features_raw.csv", index_col=0, parse_dates=True),
        "basket": pd.read_csv(data_dir / "cleaned_association_irr.csv", index_col=0, parse_dates=True),
        "rules_env": _load_rules(data_dir / "rules_env_strong.csv"),
        "rules_irr": _load_rules(data_dir / "rules_irrigation.csv"),
        "cluster_cfg": None, "kmeans": None, "dbscan": None, "cluster_scaler": None,
        "scaled": None, "cluster_profile": None, "labels": None, "pca": None, "pcs": None,
    }
    res["n_days"] = len(res["raw"])
    if (data_dir / "cluster_config.json").exists() and (data_dir / "kmeans.pkl").exists():
        from sklearn.decomposition import PCA
        res["cluster_cfg"] = json.load(open(data_dir / "cluster_config.json", encoding="utf-8"))
        res["cluster_scaler"] = joblib.load(data_dir / "cluster_scaler.pkl")
        res["kmeans"] = joblib.load(data_dir / "kmeans.pkl")
        res["dbscan"] = joblib.load(data_dir / "dbscan.pkl")
        res["scaled"] = pd.read_csv(data_dir / "cleaned_clustering.csv", index_col=0, parse_dates=True)
        res["cluster_profile"] = pd.read_csv(data_dir / "kmeans_cluster_profile.csv", index_col=0)
        res["labels"] = pd.read_csv(data_dir / "cluster_labels.csv", index_col=0, parse_dates=True)
        res["pca"] = PCA(n_components=2, random_state=42).fit(res["scaled"].values)
        res["pcs"] = res["pca"].transform(res["scaled"].values)
    return res


# ---------- categorize a new day with the SAVED boundaries (never refit) ----------
def categorize(value: float, var: str, cfg: dict) -> str:
    """Same rule as pd.qcut: bins are (e0, e1], (e1, e2], (e2, e3]."""
    e = cfg["association_bins"][var]["edges"]
    level = LEVELS[0] if value <= e[1] else LEVELS[1] if value <= e[2] else LEVELS[2]
    return f"{var}_{level}"


def sample_items(sample: dict, cfg: dict) -> dict:
    """{'Temp': 'Temp_High', ...} for the 5 environment variables."""
    return {var: categorize(sample[meta["column"]], var, cfg)
            for var, meta in cfg["association_bins"].items() if var != "Irr"}


def bin_range(item: str, cfg: dict) -> str:
    var, level = item.split("_")
    e = cfg["association_bins"][var]["edges"]
    unit = cfg["features"].get(cfg["association_bins"][var]["column"], "")
    if level == "Low":
        return f"up to {e[1]:.2f} {unit}"
    if level == "Medium":
        return f"{e[1]:.2f} to {e[2]:.2f} {unit}"
    return f"above {e[2]:.2f} {unit}"


def irrigation_ranges(cfg: dict) -> dict:
    e = cfg["association_bins"]["Irr"]["edges"]
    return {"Irr_Low": f"up to {e[1]:.1f} L/m²/day", "Irr_Medium": f"{e[1]:.1f} to {e[2]:.1f} L/m²/day",
            "Irr_High": f"above {e[2]:.1f} L/m²/day"}


# ---------- rule matching ----------
def match_rules(items: set, rules: pd.DataFrame) -> pd.DataFrame:
    """Rules whose whole 'IF' part is true for this day."""
    items = set(items)
    return rules[rules["ante"].apply(lambda a: a <= items)].copy()


def irrigation_summary(items: set, rules_irr: pd.DataFrame, n_days: int) -> list[dict]:
    """For each irrigation level: the matching rule with the highest lift (None-free list)."""
    m = match_rules(items, rules_irr)
    out = []
    for lvl in IRR_ITEMS:
        sub = m[m["cons"].apply(lambda c: lvl in c)].sort_values(["lift", "days"], ascending=False)
        if sub.empty:
            continue
        best = sub.iloc[0]
        base = round(best["antecedent support"] * n_days)       # days with the IF part
        out.append({"level": lvl, "if": pretty_set(best["ante"]), "days_if": int(base),
                    "days_both": int(best["days"]), "confidence": float(best["confidence"]),
                    "lift": float(best["lift"]), "strength": best["strength"], "n_rules": len(sub)})
    return sorted(out, key=lambda r: -r["lift"])


def environment_patterns(items: set, rules_env: pd.DataFrame) -> pd.DataFrame:
    """Strong environment rules that apply, and whether their THEN part also holds in this sample."""
    m = match_rules(items, rules_env)
    m["holds"] = m["cons"].apply(lambda c: set(c) <= set(items))
    return m.sort_values("lift", ascending=False)


# ---------- input checks ----------
def out_of_range(sample: dict, raw: pd.DataFrame) -> list[str]:
    msgs = []
    for k, v in sample.items():
        lo, hi = float(raw[k].min()), float(raw[k].max())
        if not lo <= v <= hi:
            msgs.append(f"{k} = {v:g} is outside the range seen in the data ({lo:.1f} to {hi:.1f}).")
    return msgs


# ---------- optional clustering ----------
def has_clusters(res: dict) -> bool:
    return res["kmeans"] is not None


def cluster_features(res: dict) -> list[str]:
    return list(res["cluster_cfg"]["features"])


def dbscan_label(x_scaled: np.ndarray, res: dict) -> tuple[int, float]:
    """Standard way to label a NEW point with a fitted DBSCAN: the label of the nearest core sample if it is
    within eps, otherwise -1 (noise = unusual). Returns (label, distance to the nearest core sample)."""
    db = res["dbscan"]
    d = np.linalg.norm(db.components_ - x_scaled, axis=1)
    i = int(np.argmin(d))
    return (int(db.labels_[db.core_sample_indices_[i]]) if d[i] <= db.eps else -1), float(d[i])


def predict_cluster(sample: dict, res: dict):
    """K-Means group + DBSCAN unusual-day check for one new day. None when no clustering model is installed."""
    if not has_clusters(res):
        return None
    x = res["cluster_scaler"].transform(pd.DataFrame([sample])[cluster_features(res)])
    cid = int(res["kmeans"].predict(x)[0])
    meta = res["cluster_cfg"]["clusters"][str(cid)]
    prof = res["cluster_profile"].loc[cid]
    _, dist = dbscan_label(x[0], res)
    return {"id": cid, "name": meta["name"], "desc": meta["desc"], "color": meta["color"],
            "n_days": int(prof["n_days"]), "irr": float(prof["Irr"]), "drain": float(prof["Drain"]),
            "unusual": dist > res["dbscan"].eps, "dbscan_distance": dist, "eps": float(res["dbscan"].eps),
            "xy": [float(v) for v in res["pca"].transform(x)[0]]}


def cluster_table(res: dict) -> pd.DataFrame | None:
    """Average of each cluster (from the clustering notebook), with names."""
    if not has_clusters(res):
        return None
    t = res["cluster_profile"].copy()
    t.insert(0, "Cluster", [res["cluster_cfg"]["clusters"][str(i)]["name"] for i in t.index])
    return t.drop(columns=["Drain_ratio"], errors="ignore")


def unusual_days(res: dict) -> list:
    """Days DBSCAN called noise in the clustering notebook."""
    if not has_clusters(res):
        return []
    return list(res["labels"].index[res["labels"]["dbscan"] == -1])
