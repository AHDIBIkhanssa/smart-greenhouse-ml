# GreenHouse AI (Streamlit)

## Run
```
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `app.py` - the interface (Dashboard, Analyze, Patterns, Clusters, History, About)
- `engine.py` - the logic (categorize a new day, match rules). No Streamlit code, so it is testable.
- `ui.py` - the design: CSS, icons, charts, level meters (HTML/SVG, no Streamlit code)
- `data/` - everything the app loads. Nothing is trained in the app.
  - `feature_config.json`, `scaler.pkl`, `daily_features_raw.csv`, `cleaned_clustering.csv`, `cleaned_association_irr.csv` (from notebook 02)
  - `rules_env_strong.csv`, `rules_irrigation.csv` (from the association notebook)
  - clustering files (see below)
- `tests/test_engine.py` - checks the logic and that every rule matches the data
- `tests/smoke_app.py` - runs every page with a fake Streamlit

## Clustering files (from the clustering notebook)
`data/` already contains them: `cluster_config.json` (features, cluster names), `cluster_scaler.pkl`, `kmeans.pkl`,
`dbscan.pkl`, `cleaned_clustering.csv`, `kmeans_cluster_profile.csv`, `cluster_labels.csv`.
If you change the clustering (other k, other features), re-export them from the notebook and edit the names in
`cluster_config.json`. Without `cluster_config.json` and `kmeans.pkl` the app still works and hides the cluster parts.

Add this at the end of the clustering notebook so it produces the files itself:
```python
import joblib
joblib.dump(scaler, "cluster_scaler.pkl"); joblib.dump(km, "kmeans.pkl"); joblib.dump(db, "dbscan.pkl")
```

## Deploy (public link for the oral session)
Push the `app/` folder to GitHub, then create the app on Streamlit Community Cloud with `app.py` as main file.
