"""GreenHouse AI - visual components. Every function returns an HTML string for st.markdown(..., unsafe_allow_html=True).
Kept free of Streamlit code so the design can be previewed and tested on its own."""
from __future__ import annotations
import math
import pandas as pd

# ---------------------------------------------------------------- tokens
FOREST, LEAF, MINT, CARD, LINE, INK, MUTED = "#0B3B2C", "#1E8E5A", "#EEF6F1", "#FFFFFF", "#D5E6DB", "#12301F", "#5B7565"
VARS = {  # key: (label, icon, colour, unit)
    "Temp": ("Temperature", "thermo", "#E8833A", "°C"),
    "Humidity": ("Humidity", "drop", "#2D8FD5", "%"),
    "Radiation": ("Solar radiation", "sun", "#E0A21B", "MJ/m²/day"),
    "Moisture": ("Substrate water", "sprout", "#1E8E5A", "%"),
    "EC": ("Substrate EC", "flask", "#7B6CD9", "dS/m"),
}
LEVEL_NAMES = ["Low", "Medium", "High"]


def h(s: str) -> str:
    """Collapse to one line: indented / blank lines would turn into a markdown code block."""
    return "".join(line.strip() for line in s.strip().splitlines())


CSS = h("""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, .stApp, h1, h2, h3, h4, p, label, button, input, textarea, [data-testid="stMarkdownContainer"]
 {font-family:'Manrope','Segoe UI',system-ui,sans-serif;}
.stApp {background:#F1F7F3;}
.block-container {padding-top:1rem; padding-bottom:3rem; max-width:1180px;}
#MainMenu, footer, [data-testid="stMainMenu"], [data-testid="stAppDeployButton"], .stDeployButton, [data-testid="stDecoration"] {display:none !important;}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] {display:none !important;}
header[data-testid="stHeader"] {background:transparent;}
h1,h2,h3 {color:#12301F; letter-spacing:-0.01em;}

/* top navigation bar: the row that contains the page radio */
.gh-brand {display:flex; align-items:center; gap:12px;}
.gh-brand .logo {width:44px; height:44px; border-radius:13px; background:rgba(255,255,255,.12); display:flex; align-items:center; justify-content:center;}
.gh-brand b {display:block; font-size:1.2rem; font-weight:800; line-height:1.1; color:#fff;}
.gh-brand span {font-size:.76rem; color:#BFE0CC;}

/* top navigation: secondary buttons are tabs, the primary one is the active page */
.stButton > button[kind="secondary"], button[data-testid="stBaseButton-secondary"] {background:#fff; color:#145A41; border:1px solid #D5E6DB; border-radius:12px; font-weight:700; padding:.55rem .6rem; transition:all .15s;}
.stButton > button[kind="secondary"]:hover, button[data-testid="stBaseButton-secondary"]:hover {background:#E3F1E8; border-color:#1E8E5A; color:#0B3B2C;}
.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {background:#1E8E5A; border:0; color:#fff; border-radius:12px; font-weight:700; box-shadow:0 6px 16px rgba(30,142,90,.28);}
/* widgets */
.stButton > button[kind="primary"], .stDownloadButton > button {background:#1E8E5A; border:0; color:#fff; border-radius:12px; padding:.7rem 1.4rem; font-weight:700; box-shadow:0 6px 16px rgba(30,142,90,.28);}
.stButton > button[kind="primary"]:hover {background:#17734A; border:0;}
[data-testid="stNumberInput"] input {border-radius:10px;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:18px; border-color:#D5E6DB; background:#fff;}
[data-testid="stTabs"] button[aria-selected="true"] {color:#1E8E5A; font-weight:700;}

/* components */
.gh-hero {position:relative; overflow:hidden; border-radius:22px; padding:34px 36px; min-height:210px; display:flex; align-items:center; justify-content:space-between; gap:20px; color:#fff;
 background:radial-gradient(120% 140% at 85% 0%, #2E9D68 0%, #145A41 45%, #0B3B2C 100%); box-shadow:0 14px 34px rgba(11,59,44,.25);}
.gh-hero h1 {color:#fff; font-size:2.25rem; font-weight:800; margin:0 0 8px 0; line-height:1.1;}
.gh-hero p {color:#D4EBDD; margin:0 0 16px 0; max-width:470px; font-size:1.02rem; line-height:1.5;}
.gh-hero .art {flex:0 0 auto; width:min(46%,430px);}
.gh-pill {display:inline-block; padding:5px 13px; border-radius:999px; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.22); color:#fff; font-size:.82rem; font-weight:600; margin:0 8px 6px 0;}
.gh-title {display:flex; align-items:center; gap:12px; margin:6px 0 4px 0;}
.gh-title .ic {width:46px; height:46px; border-radius:14px; background:#DDEFE4; display:flex; align-items:center; justify-content:center;}
.gh-title h2 {margin:0; font-size:1.7rem; font-weight:800;}
.gh-sub {color:#5B7565; margin:0 0 18px 58px; font-size:.98rem;}
.gh-grid {display:grid; gap:14px; grid-template-columns:repeat(auto-fit,minmax(215px,1fr)); margin:16px 0;}
.gh-kpi {background:#fff; border:1px solid #D5E6DB; border-radius:18px; padding:16px 18px; display:flex; gap:14px; align-items:center; box-shadow:0 2px 8px rgba(11,59,44,.05);}
.gh-kpi .ic {flex:0 0 auto; width:50px; height:50px; border-radius:15px; display:flex; align-items:center; justify-content:center;}
.gh-kpi .lab {color:#5B7565; font-size:.84rem; font-weight:600;}
.gh-kpi .val {font-size:1.75rem; font-weight:800; color:#12301F; line-height:1.15; white-space:nowrap;}
.gh-kpi .val small {font-size:.82rem; font-weight:600; color:#5B7565; margin-left:4px;}
.gh-kpi .note {color:#7A9285; font-size:.78rem; margin-top:1px;}
.gh-card {background:#fff; border:1px solid #D5E6DB; border-radius:18px; padding:18px 20px; margin-bottom:14px; box-shadow:0 2px 8px rgba(11,59,44,.05);}
.gh-card h3 {margin:0 0 2px 0; font-size:1.12rem; font-weight:800;}
.gh-card .sub {color:#5B7565; font-size:.86rem; margin-bottom:10px;}
.gh-chip {display:inline-block; padding:3px 11px; border-radius:999px; font-size:.78rem; font-weight:700;}
.gh-chip.strong {background:#1E8E5A; color:#fff;} .gh-chip.moderate {background:#F2B84B; color:#3b2a00;} .gh-chip.weak {background:#DDE2DD; color:#40483f;}
.gh-legend {display:flex; flex-direction:column; gap:9px; margin-top:6px;}
.gh-legend div {display:flex; align-items:center; gap:10px; font-size:.9rem;}
.gh-legend i {width:12px; height:12px; border-radius:4px; display:inline-block;}
.gh-legend b {margin-left:auto;}
.gh-legend span {color:#5B7565; font-size:.8rem;}
.gh-strip {display:grid; grid-template-columns:215px 1fr; gap:16px; align-items:center; padding:11px 0; border-bottom:1px dashed #E0ECE4;}
.gh-strip:last-child {border-bottom:0;}
.gh-strip .name {display:flex; gap:11px; align-items:center;}
.gh-strip .name .ic {width:38px; height:38px; border-radius:12px; display:flex; align-items:center; justify-content:center;}
.gh-strip .name b {display:block; font-size:.95rem;} .gh-strip .name span {display:block; color:#5B7565; font-size:.84rem; white-space:nowrap;}
.gh-track {position:relative; display:grid; grid-template-columns:repeat(3,1fr); gap:4px; height:14px;}
.gh-track div {border-radius:7px;}
.gh-mark {position:absolute; top:-5px; width:24px; height:24px; margin-left:-12px; border-radius:50%; background:#fff; border:5px solid; box-shadow:0 2px 8px rgba(0,0,0,.25);}
.gh-lv {display:grid; grid-template-columns:repeat(3,1fr); gap:4px; margin-top:20px; font-size:.76rem; color:#7A9285; text-align:center;}
.gh-lv b {color:#12301F;}
.gh-tiles {display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px;}
.gh-tile {border:1.5px solid #D5E6DB; border-radius:16px; padding:15px 16px; background:#fff; position:relative;}
.gh-tile.off {background:#F6F9F7; opacity:.6;}
.gh-tile.best {border-color:#1E8E5A; box-shadow:0 8px 22px rgba(30,142,90,.18);}
.gh-tile .lv {font-weight:800; font-size:1.02rem;} .gh-tile .rg {color:#5B7565; font-size:.8rem; margin-bottom:8px;}
.gh-tile .big {font-size:2rem; font-weight:800; line-height:1.1; color:#12301F;}
.gh-tile .meter {height:7px; background:#E6EFE9; border-radius:5px; margin:8px 0;} .gh-tile .meter i {display:block; height:100%; border-radius:5px; background:#1E8E5A;}
.gh-tile .t {color:#40574A; font-size:.84rem; line-height:1.45;}
.gh-tag {position:absolute; top:-11px; right:14px; background:#1E8E5A; color:#fff; font-size:.72rem; font-weight:700; padding:3px 10px; border-radius:999px;}
.gh-rule {display:flex; gap:14px; align-items:center;}
.gh-rule .num {font-size:2.1rem; font-weight:800; color:#1E8E5A; min-width:70px;}
.gh-note {background:#E1F0F8; border:1px solid #BFDDEE; color:#154A68; border-radius:14px; padding:14px 18px; display:flex; gap:12px; align-items:flex-start; font-size:.92rem; line-height:1.5;}
.gh-empty {text-align:center; padding:40px 20px; color:#5B7565;}
.gh-empty h3 {color:#12301F; margin:12px 0 4px 0;}
.gh-feat {display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:14px; margin:12px 0;}
@media (max-width:760px){ .gh-hero{flex-direction:column; align-items:flex-start;} .gh-hero .art{width:100%;} .gh-strip{grid-template-columns:1fr;} .gh-tiles{grid-template-columns:1fr;} }
</style>""")

# ---------------------------------------------------------------- icons
_ICON = {
    "thermo": '<path d="M14 14.8V5a2 2 0 0 0-4 0v9.8a4 4 0 1 0 4 0z"/>',
    "drop": '<path d="M12 3c3 4 6 7 6 10.5A6 6 0 0 1 6 13.5C6 10 9 7 12 3z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "sprout": '<path d="M12 21v-9"/><path d="M12 12c0-4-3-6-7-6 0 4 3 6 7 6z"/><path d="M12 14c0-3 2.5-5 6-5 0 3-2.5 5-6 5z"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 10a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-10V3"/>',
    "leaf": '<path d="M5 19C5 10 10 5 20 4c0 10-5 15-14 15z"/><path d="M5 19c3-5 6-8 10-10"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
    "cluster": '<circle cx="7" cy="8" r="3"/><circle cx="17" cy="9" r="3"/><circle cx="12" cy="17" r="3"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
}


def icon(name: str, color: str = LEAF, size: int = 24) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{_ICON[name]}</svg>')


def _tint(hex_color: str, a: float) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{a})"


# ---------------------------------------------------------------- layout blocks
_HERO_ART = h("""<svg viewBox="0 0 440 230" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".30"/><stop offset="1" stop-color="#fff" stop-opacity=".06"/></linearGradient></defs>
<circle cx="372" cy="46" r="26" fill="#F7C65A"/><circle cx="372" cy="46" r="40" fill="#F7C65A" opacity=".18"/>
<path d="M30 200V112L110 52 220 20 330 52 410 112V200Z" fill="url(#gl)" stroke="#CDEBD9" stroke-width="2.2" stroke-linejoin="round"/>
<path d="M220 20V200M165 36V200M275 36V200M110 52V200M330 52V200M70 82V200M370 82V200M30 112H410M70 82H370" stroke="#CDEBD9" stroke-width="1.4" opacity=".75" fill="none"/>
<path d="M0 200H440" stroke="#CDEBD9" stroke-width="2.4"/>
<g fill="#5FD08F"><ellipse cx="60" cy="188" rx="13" ry="7" transform="rotate(-30 60 188)"/><ellipse cx="82" cy="186" rx="13" ry="7" transform="rotate(25 82 186)"/>
<ellipse cx="140" cy="188" rx="13" ry="7" transform="rotate(-30 140 188)"/><ellipse cx="162" cy="186" rx="13" ry="7" transform="rotate(25 162 186)"/>
<ellipse cx="238" cy="188" rx="13" ry="7" transform="rotate(-30 238 188)"/><ellipse cx="260" cy="186" rx="13" ry="7" transform="rotate(25 260 186)"/>
<ellipse cx="320" cy="188" rx="13" ry="7" transform="rotate(-30 320 188)"/><ellipse cx="342" cy="186" rx="13" ry="7" transform="rotate(25 342 186)"/></g>
<g stroke="#5FD08F" stroke-width="3" stroke-linecap="round"><path d="M71 200V190M151 200V190M249 200V190M331 200V190"/></g>
<path d="M0 214C80 204 160 224 240 214S380 204 440 214" stroke="#8FE0B1" stroke-width="2" fill="none" opacity=".5"/></svg>""")


def hero(title: str, text: str, pills: list[str]) -> str:
    chips = "".join(f'<span class="gh-pill">{p}</span>' for p in pills)
    return h(f'<div class="gh-hero"><div><h1>{title}</h1><p>{text}</p>{chips}</div><div class="art">{_HERO_ART}</div></div>')


def page_title(text: str, sub: str, ic: str = "leaf") -> str:
    return h(f'<div class="gh-title"><div class="ic">{icon(ic, LEAF, 26)}</div><h2>{text}</h2></div><p class="gh-sub">{sub}</p>')


def kpi(ic: str, color: str, label: str, value: str, unit: str = "", note: str = "") -> str:
    return h(f'<div class="gh-kpi"><div class="ic" style="background:{_tint(color, .14)}">{icon(ic, color, 26)}</div>'
             f'<div><div class="lab">{label}</div><div class="val">{value}<small>{unit}</small></div>'
             f'<div class="note">{note}</div></div></div>')


def kpi_row(cards: list[str]) -> str:
    return h(f'<div class="gh-grid">{"".join(cards)}</div>')


def card(title: str, sub: str, body: str) -> str:
    return h(f'<div class="gh-card"><h3>{title}</h3><div class="sub">{sub}</div>{body}</div>')


def chip(text: str, cls: str = "") -> str:
    return f'<span class="gh-chip {cls}">{text}</span>'


def info_box(text: str) -> str:
    return h(f'<div class="gh-note">{icon("info", "#154A68", 22)}<div>{text}</div></div>')


def empty_state(ic: str, title: str, text: str) -> str:
    return h(f'<div class="gh-card gh-empty">{icon(ic, "#9DB8A8", 44)}<h3>{title}</h3><div>{text}</div></div>')


def feature_cards(items: list[tuple[str, str, str]]) -> str:
    cards = "".join(h(f'<div class="gh-card" style="margin:0"><div class="gh-title" style="margin:0 0 6px 0"><div class="ic">{icon(i)}</div></div>'
                      f'<h3>{t}</h3><div class="sub" style="margin:0">{d}</div></div>') for i, t, d in items)
    return h(f'<div class="gh-feat">{cards}</div>')


# ---------------------------------------------------------------- charts (inline SVG, themed)
def line_panel(dates, values, color: str, title: str, unit: str, uid: str, kind: str = "line", digits: int = 1) -> str:
    vals = [float(v) for v in values]
    n, W, H = len(vals), 640, 150
    pl, pr, pt, pb = 46, 12, 12, 26
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.18 or 1
    ymin, ymax = lo - pad, hi + pad
    if kind == "bars":
        ymin = 0
        ymax = hi * 1.1
    X = lambda i: pl + (W - pl - pr) * (i / max(n - 1, 1))
    Y = lambda v: pt + (H - pt - pb) * (1 - (v - ymin) / (ymax - ymin))
    grid = ""
    for k in range(3):
        v = ymin + (ymax - ymin) * k / 2
        grid += (f'<line x1="{pl}" x2="{W - pr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#E3EEE7"/>'
                 f'<text x="{pl - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" font-size="11" fill="#7A9285">{v:.0f}</text>')
    xt = ""
    seen = set()
    for i, d in enumerate(dates):
        key = (d.year, d.month)
        if key not in seen and d.day <= 7:
            seen.add(key)
            xt += f'<text x="{X(i):.1f}" y="{H - 6}" font-size="11" fill="#7A9285" text-anchor="middle">{d:%b}</text>'
    avg = sum(vals) / n
    if kind == "bars":
        bw = (W - pl - pr) / n * 0.72
        body = "".join(f'<rect x="{X(i) - bw / 2:.1f}" y="{Y(v):.1f}" width="{bw:.1f}" height="{max(Y(ymin) - Y(v), 0.5):.1f}" rx="1.5" fill="{color}" opacity=".85"/>'
                       for i, v in enumerate(vals))
    else:
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
        area = f"{pl},{Y(ymin):.1f} {pts} {W - pr},{Y(ymin):.1f}"
        body = (f'<defs><linearGradient id="g{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity=".28"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
                f'<polygon points="{area}" fill="url(#g{uid})"/><polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')
    tips = "".join(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="6" fill="transparent"><title>{d:%b %d}: {v:.{digits}f} {unit}</title></circle>'
                   for i, (d, v) in enumerate(zip(dates, vals)))
    avg_line = (f'<line x1="{pl}" x2="{W - pr}" y1="{Y(avg):.1f}" y2="{Y(avg):.1f}" stroke="{color}" stroke-dasharray="4 4" opacity=".55"/>'
                if kind != "bars" else "")
    head = (f'<div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:.95rem">{title}</b>'
            f'<span style="color:#5B7565;font-size:.8rem">average <b style="color:{color}">{avg:.{digits}f} {unit}</b></span></div>')
    return h(f'<div style="margin-bottom:6px">{head}<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{grid}{xt}{avg_line}{body}{tips}</svg></div>')


def donut(parts: list[tuple[str, float, str, str]], center_big: str, center_small: str) -> str:
    """parts: (label, value, colour, subtitle)"""
    total = sum(p[1] for p in parts)
    r, C = 52, 2 * math.pi * 52
    off, segs = 0.0, ""
    for _, v, col, _ in parts:
        L = C * v / total
        segs += (f'<circle cx="70" cy="70" r="{r}" fill="none" stroke="{col}" stroke-width="20" stroke-dasharray="{max(L - 3, 0):.1f} {C - max(L - 3, 0):.1f}" '
                 f'stroke-dashoffset="{-off:.1f}" transform="rotate(-90 70 70)"/>')
        off += L
    svg = (f'<svg viewBox="0 0 140 140" width="150" style="display:block;margin:0 auto">{segs}'
           f'<text x="70" y="68" text-anchor="middle" font-size="26" font-weight="800" fill="{INK}">{center_big}</text>'
           f'<text x="70" y="86" text-anchor="middle" font-size="10.5" fill="#5B7565">{center_small}</text></svg>')
    leg = "".join(f'<div><i style="background:{c}"></i><span style="color:{INK};font-size:.92rem;font-weight:600">{lab}</span>'
                  f'<span>{sub}</span><b>{int(v)} days</b></div>' for lab, v, c, sub in parts)
    return h(f'{svg}<div class="gh-legend">{leg}</div>')


# ---------------------------------------------------------------- analyze visuals
def strip_position(value: float, edges: list[float]) -> tuple[float, int, bool]:
    """Position (0-1) of a value on a 3-part track, level index, and whether it is outside the data range."""
    oor = value < edges[0] or value > edges[3]
    v = min(max(value, edges[0]), edges[3])
    i = 0 if v <= edges[1] else 1 if v <= edges[2] else 2
    lo, hi = edges[i], edges[i + 1]
    frac = 0 if hi == lo else (v - lo) / (hi - lo)
    return (i + min(max(frac, 0.03), 0.97)) / 3, i, oor


def level_strip(var: str, value: float, edges: list[float], unit_override: str | None = None) -> str:
    label, ic, col, unit = VARS[var]
    pos, lvl, oor = strip_position(value, edges)
    shades = [_tint(col, .22), _tint(col, .5), col]
    track = "".join(f'<div style="background:{s}"></div>' for s in shades)
    ranges = [f"up to {edges[1]:.1f}", f"{edges[1]:.1f} to {edges[2]:.1f}", f"above {edges[2]:.1f}"]
    lv = "".join(f'<div>{("<b>" if k == lvl else "")}{LEVEL_NAMES[k]}{("</b>" if k == lvl else "")}<br>{ranges[k]}</div>' for k in range(3))
    flag = ' <span style="color:#C0392B;font-weight:700">outside data range</span>' if oor else ""
    return h(f'<div class="gh-strip"><div class="name"><div class="ic" style="background:{_tint(col, .14)}">{icon(ic, col, 21)}</div>'
             f'<div><b>{label}</b><span>{round(value, 2):g} {unit_override or unit}</span><span><b style="display:inline;color:{col}">{LEVEL_NAMES[lvl]}</b>{flag}</span></div></div>'
             f'<div><div class="gh-track">{track}<div class="gh-mark" style="left:{pos * 100:.1f}%;border-color:{col}"></div></div><div class="gh-lv">{lv}</div></div></div>')


def irrigation_tiles(summary: list[dict], ranges: dict, pretty) -> str:
    by = {r["level"]: r for r in summary}
    best = summary[0]["level"] if summary else None
    tiles = ""
    for key, name in zip(["Irr_Low", "Irr_Medium", "Irr_High"], LEVEL_NAMES):
        r = by.get(key)
        if r is None:
            tiles += h(f'<div class="gh-tile off"><div class="lv">{name}</div><div class="rg">{ranges[key]}</div>'
                       f'<div class="t">No matching pattern</div></div>')
            continue
        tag = '<span class="gh-tag">Strongest match</span>' if key == best else ""
        tiles += h(f'<div class="gh-tile {"best" if key == best else ""}">{tag}<div class="lv">{name}</div><div class="rg">{ranges[key]}</div>'
                   f'<div class="big">{r["confidence"]:.0%}</div><div class="meter"><i style="width:{r["confidence"] * 100:.0f}%"></i></div>'
                   f'<div class="t"><b>{r["days_both"]}</b> of {r["days_if"]} days with {r["if"]}</div>'
                   f'<div style="margin-top:8px">{chip(r["strength"], r["strength"])} <span style="color:#5B7565;font-size:.78rem">lift {r["lift"]:.2f}</span></div></div>')
    return h(f'<div class="gh-tiles">{tiles}</div>')


def pattern_card(r: dict, rng: str) -> str:
    return h(f'<div class="gh-card" style="margin:0"><div class="gh-rule"><div class="num">{r["days_both"]}<small style="font-size:.8rem;color:#5B7565"> days</small></div>'
             f'<div><div style="font-weight:800">{r["if"].capitalize()}</div><div style="color:#5B7565;font-size:.88rem">usually came with irrigation {r["level"].split("_")[1].lower()} ({rng})</div>'
             f'<div style="margin-top:6px">{chip(r["strength"], r["strength"])} <span style="color:#5B7565;font-size:.78rem">confidence {r["confidence"]:.0%} · lift {r["lift"]:.2f}</span></div></div></div></div>')


def highlights(rows: list[tuple[str, str, str, str, str]]) -> str:
    """rows: (icon, colour, label, value, date)"""
    items = "".join(
        f'<div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px dashed #E0ECE4">'
        f'<div style="width:38px;height:38px;border-radius:12px;background:{_tint(c, .14)};display:flex;align-items:center;justify-content:center">{icon(i, c, 21)}</div>'
        f'<div style="flex:1"><div style="font-size:.84rem;color:#5B7565">{lab}</div><div style="font-weight:800">{val}</div></div>'
        f'<div style="color:#7A9285;font-size:.82rem">{d}</div></div>' for i, c, lab, val, d in rows)
    return h(items)


# ---------------------------------------------------------------- clusters
def scatter(pcs, labels, cluster_meta: dict, unusual_mask, dates, explained, point=None) -> str:
    """PCA scatter. Colour = K-Means cluster, dark ring = DBSCAN unusual day, star = the day the user entered."""
    W, H, pl, pr, pt, pb = 640, 380, 52, 16, 14, 44
    xs = [p[0] for p in pcs] + ([point[0]] if point else [])
    ys = [p[1] for p in pcs] + ([point[1]] if point else [])
    x0, x1, y0, y1 = min(xs) - .4, max(xs) + .4, min(ys) - .4, max(ys) + .4
    X = lambda v: pl + (W - pl - pr) * (v - x0) / (x1 - x0)
    Y = lambda v: pt + (H - pt - pb) * (1 - (v - y0) / (y1 - y0))
    grid = "".join(f'<line x1="{pl}" x2="{W - pr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#E3EEE7"/>' for v in range(int(y0) + 1, int(y1) + 1))
    grid += "".join(f'<line y1="{pt}" y2="{H - pb}" x1="{X(v):.1f}" x2="{X(v):.1f}" stroke="#E3EEE7"/>' for v in range(int(x0) + 1, int(x1) + 1))
    dots = ""
    for (px, py), lab, un, d in zip(pcs, labels, unusual_mask, dates):
        m = cluster_meta[str(int(lab))]
        ring = f' stroke="#12301F" stroke-width="1.8"' if un else ' stroke="#fff" stroke-width="1"'
        dots += (f'<circle cx="{X(px):.1f}" cy="{Y(py):.1f}" r="{6 if un else 5}" fill="{m["color"]}" opacity=".85"{ring}>'
                 f'<title>{d:%b %d}: {m["name"]}{" (unusual)" if un else ""}</title></circle>')
    star = ""
    if point:
        cx, cy, r = X(point[0]), Y(point[1]), 13
        pts = " ".join(f"{cx + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5):.1f},{cy - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5):.1f}" for i in range(10))
        star = f'<polygon points="{pts}" fill="#12301F" stroke="#fff" stroke-width="2"><title>The day you entered</title></polygon>'
    axes = (f'<text x="{(pl + W - pr) / 2:.0f}" y="{H - 10}" text-anchor="middle" font-size="12" fill="#5B7565">PCA 1 ({explained[0]:.0%} of the variation)</text>'
            f'<text transform="translate(14 {(pt + H - pb) / 2:.0f}) rotate(-90)" text-anchor="middle" font-size="12" fill="#5B7565">PCA 2 ({explained[1]:.0%})</text>')
    leg = "".join(f'<span style="display:inline-flex;align-items:center;gap:6px;margin-right:16px"><i style="width:11px;height:11px;border-radius:50%;background:{m["color"]};display:inline-block"></i>{m["name"]}</span>'
                  for m in cluster_meta.values())
    leg += '<span style="display:inline-flex;align-items:center;gap:6px;margin-right:16px"><i style="width:11px;height:11px;border-radius:50%;border:2px solid #12301F;display:inline-block"></i>unusual day (DBSCAN)</span>'
    if point:
        leg += '<span style="display:inline-flex;align-items:center;gap:6px">&#9733; the day you entered</span>'
    return h(f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{grid}{axes}{dots}{star}</svg>'
             f'<div style="font-size:.84rem;color:#40574A;margin-top:6px">{leg}</div>')


def cluster_result(c: dict) -> str:
    col = c["color"]
    if c["unusual"]:
        flag = (f'<div style="margin-top:12px">{chip("unusual day", "moderate")} <span style="color:#40574A;font-size:.88rem">'
                f'It is far from every dense group of days in the season (distance {c["dbscan_distance"]:.1f}, limit {c["eps"]:.1f}). '
                f'Treat the cluster as a rough guide.</span></div>')
    else:
        flag = (f'<div style="margin-top:12px">{chip("typical day", "strong")} <span style="color:#40574A;font-size:.88rem">'
                f'It sits close to a dense group of days in the season.</span></div>')
    stats = "".join(f'<div style="flex:1;min-width:120px"><div style="color:#5B7565;font-size:.8rem">{lab}</div><div style="font-weight:800;font-size:1.25rem">{val}</div></div>'
                    for lab, val in [("Days in this cluster", f'{c["n_days"]}'), ("Typical irrigation", f'{c["irr"]:.1f} L/m²'), ("Typical drainage", f'{c["drain"]:.1f} L/m²')])
    return h(f'<div style="display:flex;align-items:center;gap:12px"><span style="width:14px;height:14px;border-radius:50%;background:{col};display:inline-block"></span>'
             f'<span style="font-size:1.25rem;font-weight:800">Cluster {c["id"]} · {c["name"]}</span></div>'
             f'<p style="color:#40574A;margin:8px 0 14px 26px">{c["desc"]}</p>'
             f'<div style="display:flex;gap:14px;flex-wrap:wrap;margin-left:26px">{stats}</div>{flag}'
             f'<div class="sub" style="margin:12px 0 0 26px">Irrigation and drainage are averages of the days in the cluster (not inputs of the model). '
             f'They describe what happened, not what to do.</div>')


def cluster_profile_card(cid: int, meta: dict, row: dict, total: int) -> str:
    rows = [("Solar radiation", f'{row["Iglob_MJ_m2"]:.1f} MJ/m²'), ("Air humidity", f'{row["Rhair_mean"]:.0f} %'),
            ("Air temperature", f'{row["Tair_mean"]:.1f} °C'), ("Substrate water", f'{row["WC_slab1_mean"]:.0f} %'),
            ("Irrigation", f'{row["Irr"]:.1f} L/m²'), ("Drainage", f'{row["Drain"]:.1f} L/m²')]
    body = "".join(f'<div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px dashed #E0ECE4;font-size:.9rem"><span style="color:#5B7565">{a}</span><b>{b}</b></div>' for a, b in rows)
    n = int(row["n_days"])
    return h(f'<div class="gh-card" style="margin:0;border-top:5px solid {meta["color"]}"><div style="font-weight:800;font-size:1.05rem">Cluster {cid} · {meta["name"]}</div>'
             f'<div style="color:#5B7565;font-size:.85rem;margin:2px 0 8px 0">{n} days ({n / total:.0%} of the season)</div>'
             f'<div style="color:#40574A;font-size:.88rem;line-height:1.45;margin-bottom:8px">{meta["desc"]}</div>{body}</div>')


def brand_bar(n_days: int, start, end) -> str:
    return h(f'<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:14px 20px;margin-bottom:12px;border-radius:18px;'
             f'background:linear-gradient(100deg,#0F4A37 0%,#0B3B2C 60%,#082B20 100%);color:#fff;box-shadow:0 8px 22px rgba(11,59,44,.22)">'
             f'<div style="display:flex;align-items:center;gap:12px"><div style="width:44px;height:44px;border-radius:13px;background:rgba(255,255,255,.12);display:flex;align-items:center;justify-content:center">{icon("leaf", "#7BE0A8", 26)}</div>'
             f'<div><div style="font-size:1.3rem;font-weight:800;line-height:1.1;color:#fff">GreenHouse AI</div><div style="font-size:.8rem;opacity:.75;color:#fff">Pattern explorer</div></div></div>'
             f'<div style="display:flex;gap:8px;flex-wrap:wrap"><span class="gh-pill" style="margin:0">{n_days} days</span>'
             f'<span class="gh-pill" style="margin:0">{start:%b %Y} to {end:%b %Y}</span><span class="gh-pill" style="margin:0">Reference team</span></div></div>')
<<<<<<< HEAD
=======


def extremes(rows: list[tuple]) -> str:
    """One row per variable with its highest and lowest day.
    rows: (icon, colour, (label, value, date) for the highest, (label, value, date) for the lowest)"""
    def block(lab, val, d):
        return (f'<div style="flex:1;min-width:0"><div style="font-size:.8rem;color:#5B7565">{lab}</div>'
                f'<div style="font-weight:800">{val}</div><div style="color:#7A9285;font-size:.78rem">{d}</div></div>')
    items = "".join(
        f'<div style="display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px dashed #E0ECE4">'
        f'<div style="width:38px;height:38px;flex:0 0 38px;border-radius:12px;background:{_tint(c, .14)};display:flex;align-items:center;justify-content:center">{icon(i, c, 21)}</div>'
        f'{block(*hi)}{block(*lo)}</div>' for i, c, hi, lo in rows)
    return h(items)
>>>>>>> 6c7d2b8 (Smart Greenhouse ML mini project - first version)
