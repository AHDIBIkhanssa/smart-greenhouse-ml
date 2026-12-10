# Smart Greenhouse: pattern discovery with unsupervised learning
ESI-SBA - Machine Learning mini project (Dr. N. Dif)

**Question:** which greenhouse operating conditions occur together, and how do they relate to the irrigation that was applied?
**Data:** Autonomous Greenhouse Challenge, edition 2 - team `Reference` + shared `Weather` (153 clean days, Dec 2019 to May 2020).
**Methods:** K-Means and DBSCAN (clustering), Apriori and FP-Growth (association rules).
We describe patterns. We do not claim causation or an optimal irrigation amount.

## Run order
Open a terminal in this folder (notebooks use paths relative to it).
```
pip install -r requirements.txt
jupyter notebook
```
| Notebook | What it does | Writes |
|---|---|---|
| `01_Data_Preprocessing.ipynb` | load, clean, aggregate 5-minute data to one row per day | `data/processed/daily_greenhouse_clean.csv`, quality report, plots |
| `02_Features.ipynb` | feature selection, tercile categories, one-hot transactions | `data/processed/cleaned_association*.csv`, `feature_config.json` |
| `03_Clustering.ipynb` | K-Means (k=3) and DBSCAN, comparison, saves the models | `models/*.pkl`, `results/clustering/`, plots |
| `04_Association.ipynb` | Apriori and FP-Growth, rule filtering | `results/association/rules_*.csv` |

Raw data is never edited. `01` to `03` were run from this folder and reproduce exactly the files used by the app.
`04` needs `mlxtend`.

## Folders
```
data/raw/          Weather + Reference CSVs (from the challenge ZIP) and the data dictionary
data/processed/    cleaned tables produced by notebooks 01-03
models/            cluster_scaler.pkl, kmeans.pkl, dbscan.pkl, cluster_config.json
results/           plots, clustering outputs, association rules
app/               the Streamlit application (self-contained, see app/README.md)
report/            report parts (final report and slides go here)
docs/              task division
```

## The application
```
cd app
pip install -r requirements.txt
streamlit run app.py
```
`app/data/` holds a copy of the files the app loads (rules, models, tables). After re-running a notebook, copy the changed files there.
The app applies the saved rules and clusters to a day entered by the user. Nothing is trained in the app.

## Main choices
- One row per greenhouse day. 5-minute data is aggregated first, then joined with the daily `Resources` table.
- `Irr` and `Drain` are not model inputs; they are used afterwards to interpret clusters and rules.
- Clustering uses 8 scaled features (notebook 03). Association rules use 5 variables in thirds of the season (low / medium / high), which are data-relative, not agronomic thresholds.
- Association thresholds: `min_support` 0.10 (at least 16 days). Environment rules need lift >= 2, irrigation rules lift >= 1.4, both with at least 15 days.

## Limits
- 153 days from one greenhouse and one season. Neighbouring days are strongly correlated, so results are tendencies.
- One K-Means cluster has only 11 days (mostly late December).
- DBSCAN finds one large group plus unusual days, so it is used to flag unusual days, not to define groups.
