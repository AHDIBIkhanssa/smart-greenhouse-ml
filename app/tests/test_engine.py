"""Run:  python tests/test_engine.py   (or pytest)"""
import sys, tempfile, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
import engine as E

R = E.load_resources()
cfg, N = R["cfg"], R["n_days"]
MED = R["raw"].median().to_dict()

def test_categorize_edges():
    e = cfg["association_bins"]["Radiation"]["edges"]
    assert E.categorize(e[1], "Radiation", cfg) == "Radiation_Low"       # right-inclusive like qcut
    assert E.categorize(e[1] + 1e-6, "Radiation", cfg) == "Radiation_Medium"
    assert E.categorize(e[3] + 5, "Radiation", cfg) == "Radiation_High"

def test_every_training_day_gets_its_own_category():
    # re-categorizing the raw training values must reproduce the saved one-hot transactions
    for var, meta in cfg["association_bins"].items():
        cats = R["raw"].index.map(lambda d: None)  # placeholder to keep structure simple
    col = {v: m["column"] for v, m in cfg["association_bins"].items() if v != "Irr"}
    mism = 0
    for d, row in R["raw"].iterrows():
        for var, c in col.items():
            if not R["basket"].loc[d, E.categorize(row[c], var, cfg)]:
                mism += 1
    assert mism == 0, f"{mism} mismatches"

def test_rules_match_the_data():
    b = R["basket"]
    for name in ["rules_env", "rules_irr"]:
        for _, r in R[name].iterrows():
            A = b[list(r["ante"])].all(axis=1); C = b[list(r["cons"])].all(axis=1)
            assert (A & C).sum() == r["days"], (name, r["antecedents"], r["consequents"])
            assert abs((A & C).sum() / A.sum() - r["confidence"]) < 1e-6

def test_low_radiation_day():
    s = dict(MED, Iglob_MJ_m2=2.0, Tair_mean=23.0)
    items = set(E.sample_items(s, cfg).values())
    assert {"Radiation_Low", "Temp_Medium"} <= items
    out = E.irrigation_summary(items, R["rules_irr"], N)
    assert out[0]["level"] == "Irr_Low" and out[0]["lift"] > 2.4 and out[0]["days_if"] == 21

def test_high_radiation_day():
    s = dict(MED, Iglob_MJ_m2=22.0, Tair_mean=25.5, Rhair_mean=70.0)
    items = set(E.sample_items(s, cfg).values())
    out = E.irrigation_summary(items, R["rules_irr"], N)
    assert out and out[0]["level"] == "Irr_High"

def test_no_rule_case_is_empty_not_error():
    s = dict(MED, Iglob_MJ_m2=8.0, Rhair_mean=82.0, Tair_mean=24.0)  # mostly 'Medium' items
    items = set(E.sample_items(s, cfg).values())
    E.irrigation_summary(items, R["rules_irr"], N)       # must not raise
    E.environment_patterns(items, R["rules_env"])

def test_out_of_range():
    assert E.out_of_range(MED, R["raw"]) == []
    assert len(E.out_of_range(dict(MED, WC_slab1_mean=40.0), R["raw"])) == 1

def test_clusters_reproduce_the_notebook():
    """Every training day, entered as a new sample, must land in the notebook's K-Means cluster,
    and DBSCAN's 'unusual' flag must equal the notebook's noise label."""
    lab = R["labels"]; bad = 0; unusual_mismatch = 0
    for d, row in R["raw"].iterrows():
        out = E.predict_cluster(row.to_dict(), R)
        bad += out["id"] != lab.loc[d, "kmeans"]
        unusual_mismatch += out["unusual"] != (lab.loc[d, "dbscan"] == -1)
    assert bad == 0 and unusual_mismatch == 0, (bad, unusual_mismatch)

def test_cluster_outputs():
    out = E.predict_cluster(MED, R)
    assert out["id"] in (0, 1, 2) and out["name"] and out["n_days"] > 0 and len(out["xy"]) == 2
    assert len(E.cluster_table(R)) == 3 and len(E.unusual_days(R)) == 12

def test_extreme_sample_is_unusual():
    far = dict(MED, Iglob_MJ_m2=60.0, Tair_mean=40.0, WC_slab1_mean=20.0, WC_slab2_mean=20.0)
    assert E.predict_cluster(far, R)["unusual"] is True

def test_app_works_without_cluster_files():
    tmp = Path(tempfile.mkdtemp())
    for f in E.DATA.glob("*"):
        if f.name not in ("cluster_config.json", "kmeans.pkl", "dbscan.pkl"): shutil.copy(f, tmp)
    R2 = E.load_resources(tmp)
    assert E.predict_cluster(MED, R2) is None and E.cluster_table(R2) is None and E.unusual_days(R2) == []

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok ", n)
    print("ALL TESTS PASSED")
