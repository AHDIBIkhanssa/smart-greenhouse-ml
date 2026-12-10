"""GreenHouse AI - Streamlit app.   Run:  streamlit run app.py"""
from datetime import datetime
import pandas as pd
import streamlit as st
import engine as E
import ui

st.set_page_config(page_title="GreenHouse AI", page_icon="🌿", layout="wide", initial_sidebar_state="collapsed")
st.markdown(ui.CSS, unsafe_allow_html=True)


@st.cache_resource
def get_resources():
    return E.load_resources()


R = get_resources()
CFG, RAW, N = R["cfg"], R["raw"], R["n_days"]
UNITS = CFG["features"]
START, END = RAW.index.min(), RAW.index.max()

PRIMARY = [("Tair_mean", "Air temperature (daily mean)"), ("Rhair_mean", "Air humidity (daily mean)"),
           ("Iglob_MJ_m2", "Solar radiation (daily total)"), ("WC_slab1_mean", "Substrate water content"),
           ("EC_slab1_mean", "Substrate EC")]
ADVANCED = [("Tair_max", "Air temperature (daily max)"), ("Tot_PAR_mean", "Light inside, PAR (daily mean)"),
            ("WC_slab2_mean", "Substrate water content, sensor 2")]
VAR_OF = {m["column"]: v for v, m in CFG["association_bins"].items() if v != "Irr"}

st.session_state.setdefault("history", [])
st.session_state.setdefault("last", None)

# ------------------------------------------------------------------ top navigation
PAGES = ["Dashboard", "Analyze", "Patterns", "Clusters", "History", "About"]
st.session_state.setdefault("page", "Dashboard")
st.markdown(ui.brand_bar(N, START, END), unsafe_allow_html=True)
for col, name in zip(st.columns(len(PAGES), gap="small"), PAGES):
    if col.button(name, key=f"nav_{name}", use_container_width=True,
                  type="primary" if st.session_state["page"] == name else "secondary"):
        st.session_state["page"] = name
        st.rerun()
page = st.session_state["page"]
st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)


def best_per_level():
    out = []
    for lvl in E.IRR_ITEMS:
        sub = R["rules_irr"][R["rules_irr"]["cons"].apply(lambda c: lvl in c)].sort_values(["lift", "days"], ascending=False)
        if len(sub):
            b = sub.iloc[0]
            out.append({"level": lvl, "if": E.pretty_set(b["ante"]), "days_both": int(b["days"]), "confidence": float(b["confidence"]),
                        "lift": float(b["lift"]), "strength": b["strength"]})
    return out


# ------------------------------------------------------------------ Dashboard
def page_dashboard():
    st.markdown(ui.hero("Welcome to GreenHouse AI",
                        "Discover patterns in a greenhouse season and see how a new day compares with them.",
                        [f"{N} days", f"{START:%b %Y} to {END:%b %Y}", "Apriori and FP-Growth rules"]), unsafe_allow_html=True)
    t, hu, rad, wc = RAW["Tair_mean"], RAW["Rhair_mean"], RAW["Iglob_MJ_m2"], RAW["WC_slab1_mean"]
    st.markdown(ui.kpi_row([
        ui.kpi("thermo", "#E8833A", "Avg temperature", f"{t.mean():.1f}", "°C", f"season {t.min():.1f} to {t.max():.1f}"),
        ui.kpi("drop", "#2D8FD5", "Avg humidity", f"{hu.mean():.0f}", "%", f"season {hu.min():.0f} to {hu.max():.0f}"),
        ui.kpi("sun", "#E0A21B", "Avg solar radiation", f"{rad.mean():.1f}", "MJ/m²", f"per day, up to {rad.max():.0f}"),
        ui.kpi("sprout", "#1E8E5A", "Avg substrate water", f"{wc.mean():.0f}", "%", f"season {wc.min():.0f} to {wc.max():.0f}"),
    ]), unsafe_allow_html=True)

    left, right = st.columns([3, 2], gap="medium")
    with left:
        body = (ui.line_panel(RAW.index, t, "#E8833A", "Temperature", "°C", "t") +
                ui.line_panel(RAW.index, hu, "#2D8FD5", "Humidity", "%", "h", digits=0) +
                ui.line_panel(RAW.index, rad, "#E0A21B", "Solar radiation", "MJ/m²", "r", kind="bars"))
        st.markdown(ui.card("Environmental trends", "One value per day. Hover a point to read it; dashed line = season average.", body), unsafe_allow_html=True)
    with right:
        counts = R["basket"][E.IRR_ITEMS].sum()
        rng = E.irrigation_ranges(CFG)
        parts = [(n, counts[k], c, rng[k].replace(" L/m²/day", "")) for n, k, c in
                 zip(["Low", "Medium", "High"], E.IRR_ITEMS, ["#9ED8B6", "#3FB07A", "#146B49"])]
        body = ui.donut(parts, str(N), "days") + '<div class="sub" style="margin-top:12px">Irrigation in L/m²/day. Levels are thirds of this season, not agronomic targets.</div>'
        st.markdown(ui.card("Historical irrigation levels", "How many days fell in each level", body), unsafe_allow_html=True)
<<<<<<< HEAD
        hl = ui.highlights([
            ("thermo", "#E8833A", "Warmest day", f"{t.max():.1f} °C", f"{t.idxmax():%b %d}"),
            ("drop", "#2D8FD5", "Most humid day", f"{hu.max():.0f} %", f"{hu.idxmax():%b %d}"),
            ("sun", "#E0A21B", "Sunniest day", f"{rad.max():.1f} MJ/m²", f"{rad.idxmax():%b %d}"),
            ("sprout", "#1E8E5A", "Most irrigation", f"{RAW['Irr'].max():.1f} L/m²", f"{RAW['Irr'].idxmax():%b %d}")])
        st.markdown(ui.card("Season highlights", "Extreme days in the data", hl), unsafe_allow_html=True)
=======
        d = lambda s, f: f"{f(s):%b %d}"
        hl = ui.extremes([
            ("thermo", "#E8833A", ("Warmest day", f"{t.max():.1f} °C", d(t, pd.Series.idxmax)), ("Coldest day", f"{t.min():.1f} °C", d(t, pd.Series.idxmin))),
            ("drop", "#2D8FD5", ("Most humid day", f"{hu.max():.0f} %", d(hu, pd.Series.idxmax)), ("Least humid day", f"{hu.min():.0f} %", d(hu, pd.Series.idxmin))),
            ("sun", "#E0A21B", ("Sunniest day", f"{rad.max():.1f} MJ/m²", d(rad, pd.Series.idxmax)), ("Darkest day", f"{rad.min():.1f} MJ/m²", d(rad, pd.Series.idxmin))),
            ("sprout", "#1E8E5A", ("Most irrigation", f"{RAW['Irr'].max():.1f} L/m²", d(RAW["Irr"], pd.Series.idxmax)), ("Least irrigation", f"{RAW['Irr'].min():.1f} L/m²", d(RAW["Irr"], pd.Series.idxmin)))])
        st.markdown(ui.card("Season highlights", "Highest and lowest day of the season", hl), unsafe_allow_html=True)
>>>>>>> 6c7d2b8 (Smart Greenhouse ML mini project - first version)

    st.markdown(ui.h('<h3 style="margin:10px 0 2px 0;font-weight:800">Strongest irrigation patterns</h3>'
                     '<p style="color:#5B7565;margin:0 0 10px 0">The best rule found for each irrigation level.</p>'), unsafe_allow_html=True)
    rng = E.irrigation_ranges(CFG)
    cols = st.columns(3, gap="medium")
    for c, r in zip(cols, best_per_level()):
        c.markdown(ui.pattern_card(r, rng[r["level"]]), unsafe_allow_html=True)


# ------------------------------------------------------------------ Analyze
def page_analyze():
    st.markdown(ui.page_title("Analyze a greenhouse day", "Enter one day's values. The app places the day in the season's low / medium / high levels and shows which learned patterns apply.", "chart"),
                unsafe_allow_html=True)
    sample = {}
    with st.container(border=True):
        st.markdown("**Daily values**")
        cols = st.columns(3)
        for i, (key, label) in enumerate(PRIMARY):
            lo, hi, med = float(RAW[key].min()), float(RAW[key].max()), float(RAW[key].median())
            sample[key] = cols[i % 3].number_input(f"{label} ({UNITS[key]})", value=round(med, 1), step=0.1,
                                                   help=f"Seen in the data: {lo:.1f} to {hi:.1f}", key=f"in_{key}")
        with st.expander("More inputs (needed to find the cluster)"):
            c2 = st.columns(3)
            for i, (key, label) in enumerate(ADVANCED):
                sample[key] = c2[i % 3].number_input(f"{label} ({UNITS[key]})", value=round(float(RAW[key].median()), 1),
                                                     step=0.1, key=f"in_{key}")
        go = st.button("Analyze greenhouse day", type="primary")
    if go:
        items = E.sample_items(sample, CFG)
        irr = E.irrigation_summary(set(items.values()), R["rules_irr"], N)
        cluster = E.predict_cluster(sample, R)
        st.session_state["last"] = {"sample": dict(sample), "items": items, "irr": irr, "cluster": cluster,
                                    "warnings": E.out_of_range(sample, RAW)}
        st.session_state["history"].insert(0, {
            "Date & time": datetime.now().strftime("%b %d, %Y - %H:%M"),
            "Temperature (°C)": sample["Tair_mean"], "Humidity (%)": sample["Rhair_mean"],
            "Radiation (MJ/m²)": sample["Iglob_MJ_m2"], "Substrate water (%)": sample["WC_slab1_mean"],
            "EC (dS/m)": sample["EC_slab1_mean"],
            "Irrigation pattern": E.pretty(irr[0]["level"]) if irr else "no strong pattern",
            "Cluster": "-" if cluster is None else f"{cluster['id']} · {cluster['name']}"})
    if st.session_state["last"]:
        show_result(st.session_state["last"])


def cluster_scatter(point=None):
    cc = R["cluster_cfg"]["clusters"]
    return ui.scatter(R["pcs"], R["labels"]["kmeans"].values, cc, (R["labels"]["dbscan"] == -1).values, R["labels"].index,
                      R["pca"].explained_variance_ratio_, point)


def show_result(last):
    for w in last["warnings"]:
        st.warning(w + " Results for values outside the training range are unreliable.")
    strips = "".join(ui.level_strip(var, last["sample"][meta["column"]], meta["edges"])
                     for var, meta in CFG["association_bins"].items() if var != "Irr")
    st.markdown(ui.card("Where this day sits in the season",
                        "Each track is split in thirds of the season's days. The marker shows where this day falls.", strips), unsafe_allow_html=True)
    st.caption("Boundaries are thirds of this season (Dec 2019 to May 2020), not agronomic thresholds. A narrow band (like medium temperature) can flip with a small change.")

    rng = E.irrigation_ranges(CFG)
    if last["irr"]:
        body = ui.irrigation_tiles(last["irr"], rng, E.pretty)
    else:
        body = ui.info_box("No learned irrigation pattern matches this combination, so the data says nothing specific about irrigation for it.")
    st.markdown(ui.card("Irrigation seen on similar days", "What the rules say about days with the same conditions. This is history, not advice.", body), unsafe_allow_html=True)

    env = E.environment_patterns(set(last["items"].values()), R["rules_env"])
    st.markdown(ui.h('<h3 style="margin:8px 0 2px 0;font-weight:800">Typical combinations for this day</h3>'), unsafe_allow_html=True)
    if env.empty:
        st.write("No strong environment pattern starts from this combination.")
    else:
        t = pd.DataFrame({"If": env["ante"].apply(E.pretty_set), "Usually also": env["cons"].apply(E.pretty_set),
                          "Lift": env["lift"].round(2), "Days": env["days"],
                          "In this sample": env["holds"].map({True: "yes", False: "no"})}).head(8)
        st.dataframe(t, hide_index=True, use_container_width=True)
        n_no = int((~env["holds"]).sum())
        if n_no:
            st.caption(f"{n_no} of {len(env)} matching patterns do not hold for this sample, so this day is unusual compared with the season.")
    c = last["cluster"]
    if c is not None:
        st.markdown(ui.card("Which kind of day is this?", "K-Means cluster of the season this day is closest to, plus a DBSCAN check for unusual days", ui.cluster_result(c)), unsafe_allow_html=True)
        st.markdown(ui.card("Where it falls among the season's days", "PCA is a 2D picture of the data, not proof that clusters are valid",
                            cluster_scatter(point=c["xy"])), unsafe_allow_html=True)


# ------------------------------------------------------------------ Patterns
def rules_view(df, min_lift, min_days):
    d = df[(df["lift"] >= min_lift) & (df["days"] >= min_days)].sort_values("lift", ascending=False)
    t = pd.DataFrame({"If": d["ante"].apply(E.pretty_set), "Then": d["cons"].apply(E.pretty_set), "Days": d["days"],
                      "Confidence": d["confidence"].round(2), "Lift": d["lift"].round(2), "Strength": d["strength"]})
    st.caption(f"{len(t)} rule(s)")
    st.dataframe(t, hide_index=True, use_container_width=True,
                 column_config={"Confidence": st.column_config.ProgressColumn("Confidence", min_value=0.0, max_value=1.0, format="%.2f")})


def page_patterns():
    st.markdown(ui.page_title("Patterns found in the data", "Rules found with Apriori and FP-Growth. Read each as: on days with the IF part, the THEN part also happened. They describe what co-occurred, not what causes what.", "list"),
                unsafe_allow_html=True)
    ri, re_ = R["rules_irr"], R["rules_env"]
    st.markdown(ui.kpi_row([
        ui.kpi("sprout", "#1E8E5A", "Irrigation rules", str(len(ri)), "", "lift 1.4 or more, 15+ days"),
        ui.kpi("cluster", "#2D8FD5", "Environment rules", str(len(re_)), "", "lift 2 or more, 15+ days"),
        ui.kpi("chart", "#E0A21B", "Highest lift", f"{max(ri['lift'].max(), re_['lift'].max()):.2f}", "", "1 = chance"),
        ui.kpi("calendar", "#7B6CD9", "Transactions", str(N), "days", "one per greenhouse day"),
    ]), unsafe_allow_html=True)
    with st.container(border=True):
        c = st.columns(2)
        min_lift = c[0].slider("Minimum lift", 1.0, 3.0, 1.4, 0.1)
        min_days = c[1].slider("Minimum days", 10, 40, 15)
        tab1, tab2 = st.tabs(["Irrigation", "Environment"])
        with tab1:
            rules_view(ri, min_lift, min_days)
        with tab2:
            rules_view(re_, max(min_lift, 2.0), min_days)
    with st.expander("How to read days, confidence and lift"):
        st.markdown("- **Days**: days with both the IF and the THEN part.\n"
                    "- **Confidence**: share of IF days that also had the THEN part.\n"
                    "- **Lift**: confidence divided by how common the THEN part is overall. 1 = chance, above 1 = together more often than chance.\n"
                    "- **Strength**: weak below 1.5, moderate 1.5 to 2, strong 2 or more.")


# ------------------------------------------------------------------ Clusters
def page_clusters():
    st.markdown(ui.page_title("Discovered clusters", "Groups of days with similar climate and root-zone conditions, found with K-Means. DBSCAN marks the unusual days.", "cluster"), unsafe_allow_html=True)
    if not E.has_clusters(R):
        st.markdown(ui.empty_state("cluster", "The clustering model is not added yet",
                                   "Add the clustering files to <code>data/</code> (see README) and restart the app."), unsafe_allow_html=True)
        return
    from sklearn.metrics import silhouette_score
    X, lab = R["scaled"].values, R["labels"]
    cc = R["cluster_cfg"]["clusters"]
    odd = E.unusual_days(R)
    st.markdown(ui.kpi_row([
        ui.kpi("cluster", "#1E8E5A", "Clusters", str(R["cluster_cfg"]["k"]), "", "K-Means, 8 features"),
        ui.kpi("chart", "#2D8FD5", "Silhouette score", f"{silhouette_score(X, lab['kmeans']):.2f}", "", "closer to 1 is better"),
        ui.kpi("calendar", "#E0A21B", "Analyzed days", str(len(X)), "", "one row per day"),
        ui.kpi("info", "#C0504D", "Unusual days", str(len(odd)), "", "DBSCAN noise points"),
    ]), unsafe_allow_html=True)
    st.markdown(ui.card("Clusters visualization", "Each dot is one day. Hover a dot to see its date.", cluster_scatter()), unsafe_allow_html=True)
    st.markdown(ui.h('<h3 style="margin:6px 0 10px 0;font-weight:800">Cluster profiles</h3>'), unsafe_allow_html=True)
    prof = R["cluster_profile"]
    cols = st.columns(3, gap="medium")
    for c, cid in zip(cols, prof.index):
        c.markdown(ui.cluster_profile_card(int(cid), cc[str(cid)], prof.loc[cid].to_dict(), N), unsafe_allow_html=True)
    with st.expander("Full table (averages per cluster)"):
        st.dataframe(E.cluster_table(R).round(2), hide_index=True, use_container_width=True)
    days = ", ".join(f"{d:%b %d}" for d in odd)
    st.markdown(ui.card("Unusual days (DBSCAN)", "Days that do not belong to any dense group",
                        ui.h(f'<div style="color:#40574A;line-height:1.6">{days}.<br><span style="color:#5B7565;font-size:.88rem">The late-May days may reflect the end of the slab-sensor record, '
                             'so check them before calling them real anomalies.</span></div>')), unsafe_allow_html=True)
    st.markdown(ui.info_box("<b>Reading these clusters:</b> they mostly follow the winter-to-spring light gradient. The dark, wet-slab group has only 11 days "
                            "(10 of them in late December), so treat it as a tendency. Clusters describe conditions and the irrigation that was applied, not causes."), unsafe_allow_html=True)


# ------------------------------------------------------------------ History
def page_history():
    st.markdown(ui.page_title("Analysis history", "Your previous analyses in this session.", "clock"), unsafe_allow_html=True)
    h = st.session_state["history"]
    if not h:
        st.markdown(ui.empty_state("clock", "Nothing here yet", "Analyze a day and it appears here. History is kept until you close the browser tab."), unsafe_allow_html=True)
        return
    df = pd.DataFrame(h)
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.download_button("Export CSV", df.to_csv(index=False).encode("utf-8"), "analysis_history.csv", "text/csv")


# ------------------------------------------------------------------ About
def page_about():
    st.markdown(ui.hero("Smart analytics for a greener tomorrow",
                        f"GreenHouse AI explores one greenhouse season ({N} days) with unsupervised learning, and shows how a new day compares with what happened before.",
                        ["Unsupervised learning", "Association rules", "K-Means and DBSCAN"]), unsafe_allow_html=True)
    st.markdown(ui.feature_cards([
        ("list", "Association rules", "Apriori and FP-Growth on temperature, humidity, radiation, substrate water and EC, plus the historical irrigation level."),
        ("cluster", "Clustering", "K-Means groups days with similar conditions, and DBSCAN flags unusual days."),
        ("chart", "Visual summaries", "Trends, levels and rule tables that make the season readable at a glance."),
    ]), unsafe_allow_html=True)
    st.markdown(ui.info_box("<b>No training happens in this app.</b> The models are already built; the app only applies them to the values you enter."), unsafe_allow_html=True)
    st.markdown(ui.card("What it does not do", "Read before using the results",
                        ui.h('<ul style="margin:0;padding-left:20px;line-height:1.7;color:#40574A">'
                             '<li>It does not say how much to irrigate. It shows what happened on similar days.</li>'
                             '<li>Low / medium / high are thirds of this one season, not agronomic thresholds.</li>'
                             f'<li>{N} days from one greenhouse and one season: patterns are tendencies, not guarantees.</li></ul>')), unsafe_allow_html=True)


{"Dashboard": page_dashboard, "Analyze": page_analyze, "Patterns": page_patterns,
 "Clusters": page_clusters, "History": page_history, "About": page_about}[page]()
