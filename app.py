import html
import itertools
import math
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Market Basket Analysis | Online Retail",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE = Path(__file__).parent

# Corporate palette: navy base, one blue accent, one gold highlight
NAVY = "#0F2A43"
BLUE = "#1F6FB2"
BLUE_SOFT = "#9DBFE0"
TEAL = "#178F8A"
GOLD = "#C58B1F"
INK = "#14263B"
MUTED = "#66778C"
LINE = "#E1E7EE"
CANVAS = "#F3F5F8"


# =====================================================
# STYLE
# =====================================================

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, .stApp, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    color: __INK__;
}
.stApp { background: __CANVAS__; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1440px; }
h1, h2, h3 { color: __INK__ !important; font-family: 'Inter', 'Segoe UI', sans-serif !important; }
h3 { font-size: 1rem !important; font-weight: 600 !important; }

/* Sidebar: same language as the dashboard (canvas, navy band, white cards) */
[data-testid="stSidebar"] { background: __CANVAS__; border-right: 1px solid __LINE__; }
[data-testid="stSidebar"] .block-container { padding-top: 1.4rem; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.8rem; }
.side-head {
    background: linear-gradient(110deg, __NAVY__ 0%, #17436B 100%);
    border-radius: 10px; padding: 16px 18px;
}
.side-kicker { font-size: 0.68rem; letter-spacing: 0.12em; text-transform: uppercase; color: #8FB3D6; font-weight: 600; margin-bottom: 5px; }
.side-title { font-size: 1.05rem; font-weight: 700; color: #FFFFFF; }
.side-text { font-size: 0.76rem; color: #BFD3E6; line-height: 1.55; margin-top: 4px; }

div[class*="st-key-param"] {
    background: #FFFFFF; border: 1px solid __LINE__; border-radius: 10px;
    box-shadow: 0 1px 2px rgba(15,42,67,0.04), 0 4px 14px rgba(15,42,67,0.05);
    padding: 15px 17px 8px 17px;
}
div[class*="st-key-param"] [data-testid="stVerticalBlock"] { gap: 0.25rem; }
.param-head { display: flex; justify-content: space-between; align-items: center; }
.param-name { font-size: 0.86rem; font-weight: 700; color: __NAVY__; }
.param-value {
    font-size: 0.76rem; font-weight: 700; color: __BLUE__; background: #E7F0FA;
    padding: 2px 10px; border-radius: 4px; font-variant-numeric: tabular-nums;
}
.side-hint { font-size: 0.72rem; color: __MUTED__; line-height: 1.5; }
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] { display: none; }
[data-testid="stSidebar"] [data-testid="stSlider"] { padding-bottom: 0; }
[data-testid="stSidebar"] [data-testid="stCheckbox"] label p { font-size: 0.82rem; font-weight: 500; }

/* Tabs */
[data-testid="stTabs"] button { font-size: 0.9rem; font-weight: 500; color: __MUTED__; padding: 10px 18px; }
[data-testid="stTabs"] button[aria-selected="true"] { color: __NAVY__ !important; font-weight: 700; }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background-color: __NAVY__ !important; height: 3px; }

/* Header band */
.hero {
    background: linear-gradient(110deg, __NAVY__ 0%, #17436B 100%);
    border-radius: 10px;
    padding: 26px 30px;
    margin-bottom: 18px;
    display: flex; justify-content: space-between; align-items: center;
    gap: 20px; flex-wrap: wrap;
}
.hero-kicker { font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; color: #8FB3D6; margin-bottom: 6px; font-weight: 600; }
.hero h1 { color: #FFFFFF !important; font-size: 1.65rem !important; font-weight: 700 !important; margin: 0; letter-spacing: -0.01em; }
.hero-sub { color: #BFD3E6; font-size: 0.85rem; margin-top: 6px; }
.hero-filters { display: flex; gap: 8px; flex-wrap: wrap; }
.hero-chip {
    background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.18);
    color: #EAF2FA; border-radius: 6px; padding: 7px 12px; font-size: 0.75rem; font-weight: 500;
}
.hero-chip b { color: #FFFFFF; font-weight: 700; }

/* Cards */
div[class*="st-key-card"], .kpi, .rec, .insight {
    background: #FFFFFF; border: 1px solid __LINE__; border-radius: 10px;
    box-shadow: 0 1px 2px rgba(15,42,67,0.04), 0 4px 14px rgba(15,42,67,0.05);
}
div[class*="st-key-card"] { padding: 20px 22px; }
.card-title { font-size: 0.95rem; font-weight: 700; color: __NAVY__; }
.card-sub { font-size: 0.78rem; color: __MUTED__; margin: 2px 0 12px 0; line-height: 1.5; }

/* KPI */
.kpi { padding: 18px 20px; height: 100%; box-sizing: border-box; border-top: 3px solid __BLUE__; }
.kpi.gold { border-top-color: __GOLD__; }
.kpi.teal { border-top-color: __TEAL__; }
.kpi.navy { border-top-color: __NAVY__; }
.kpi-label { font-size: 0.78rem; font-weight: 600; color: __MUTED__; margin-bottom: 10px; }
.kpi-value { font-size: clamp(1.4rem, 2vw, 1.8rem); font-weight: 700; color: __NAVY__; line-height: 1.2; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.kpi-note { font-size: 0.72rem; color: #8A99AB; margin-top: 6px; }

/* Insights */
.insight { padding: 16px 20px; height: 100%; box-sizing: border-box; border-left: 3px solid __GOLD__; }
.insight-label { font-size: 0.7rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: __GOLD__; margin-bottom: 6px; }
.insight-text { font-size: 0.86rem; line-height: 1.55; color: __INK__; }
.insight-text b { color: __NAVY__; }

/* Ranked list */
.rank-row { display: grid; grid-template-columns: 24px minmax(0,1fr) auto; gap: 10px; align-items: center; padding: 9px 0; border-bottom: 1px solid #EEF2F6; }
.rank-row:last-child { border-bottom: none; }
.rank-no { font-size: 0.75rem; font-weight: 700; color: __MUTED__; font-variant-numeric: tabular-nums; }
.rank-name { font-size: 0.82rem; font-weight: 500; margin-bottom: 5px; }
.rank-track { background: #EDF1F6; height: 5px; border-radius: 3px; overflow: hidden; }
.rank-fill { height: 100%; background: __BLUE__; border-radius: 3px; }
.rank-val { font-size: 0.8rem; font-weight: 600; color: __NAVY__; font-variant-numeric: tabular-nums; }

/* Recommendation */
.rec { padding: 18px 22px; margin-bottom: 12px; display: grid; grid-template-columns: 44px minmax(0,1.3fr) minmax(0,1.3fr) minmax(0,1.1fr); gap: 22px; align-items: center; }
.rec-rank { font-size: 1.3rem; font-weight: 700; color: __BLUE__; font-variant-numeric: tabular-nums; }
.rec-label { font-size: 0.7rem; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: __MUTED__; margin-bottom: 4px; }
.rec-product { font-size: 0.9rem; font-weight: 600; line-height: 1.45; overflow-wrap: anywhere; }
.rec-product.target { color: __BLUE__; }
.rec-metrics { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 8px; }
.rec-m-label { font-size: 0.7rem; color: __MUTED__; }
.rec-m-value { font-size: 1rem; font-weight: 700; color: __NAVY__; font-variant-numeric: tabular-nums; }
.rec-foot { grid-column: 2 / -1; display: flex; align-items: center; gap: 12px; }
.rec-bar { flex: 1; background: #EDF1F6; height: 5px; border-radius: 3px; overflow: hidden; }
.rec-bar > div { height: 100%; background: __BLUE__; border-radius: 3px; }
.tag { font-size: 0.7rem; font-weight: 600; padding: 3px 9px; border-radius: 4px; white-space: nowrap; }
.tag.strong { background: #E3F4F2; color: #0F6B67; }
.tag.moderate { background: #E7F0FA; color: #1A5A94; }
.tag.weak { background: #F0F2F5; color: #5A6B7E; }

[data-testid="stDataFrame"] { border: 1px solid __LINE__; border-radius: 8px; overflow: hidden; }
[data-testid="stDownloadButton"] button {
    border: 1px solid __NAVY__; color: __NAVY__; background: #FFFFFF; font-weight: 600; border-radius: 6px;
}
[data-testid="stDownloadButton"] button:hover { background: __NAVY__; color: #FFFFFF; border-color: __NAVY__; }

.footer { color: #8A99AB; font-size: 0.74rem; text-align: center; margin-top: 28px; }

@media (max-width: 900px) {
    .rec { grid-template-columns: 1fr; gap: 12px; }
    .rec-foot { grid-column: 1; }
}
</style>
"""

for token, value in {
    "__INK__": INK, "__CANVAS__": CANVAS, "__LINE__": LINE, "__NAVY__": NAVY,
    "__MUTED__": MUTED, "__BLUE__": BLUE, "__GOLD__": GOLD, "__TEAL__": TEAL,
}.items():
    CSS = CSS.replace(token, value)

st.markdown(CSS, unsafe_allow_html=True)


# =====================================================
# HELPERS
# =====================================================

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "Segoe UI", "DejaVu Sans"],
    "axes.edgecolor": LINE,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": INK,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
})

_card_ids = itertools.count()


def card(title=None, subtitle=None):
    box = st.container(key=f"card_{next(_card_ids)}")
    if title:
        box.markdown(f'<div class="card-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    if subtitle:
        box.markdown(f'<div class="card-sub">{html.escape(subtitle)}</div>', unsafe_allow_html=True)
    return box


def kpi(label, value, note="", tone=""):
    note_html = f'<div class="kpi-note">{html.escape(note)}</div>' if note else ""
    return (
        f'<div class="kpi {tone}">'
        f'<div class="kpi-label">{html.escape(str(label))}</div>'
        f'<div class="kpi-value">{value}</div>{note_html}</div>'
    )


def insight(label, text_html):
    return (
        '<div class="insight">'
        f'<div class="insight-label">{html.escape(label)}</div>'
        f'<div class="insight-text">{text_html}</div></div>'
    )


def ranked_list(df, name_col, value_col):
    vmax = float(df[value_col].max()) or 1.0
    rows = []
    for i, (_, r) in enumerate(df.iterrows(), start=1):
        pct = float(r[value_col]) / vmax * 100
        rows.append(
            '<div class="rank-row">'
            f'<div class="rank-no">{i:02d}</div>'
            f'<div><div class="rank-name">{html.escape(str(r[name_col]))}</div>'
            f'<div class="rank-track"><div class="rank-fill" style="width:{pct:.1f}%;"></div></div></div>'
            f'<div class="rank-val">{int(r[value_col]):,}</div>'
            "</div>"
        )
    return "".join(rows)


def style_axes(ax, grid_axis="y"):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.grid(axis=grid_axis, color=LINE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9, length=0)


def lift_label(lift):
    if lift >= 3:
        return "strong", "Strong association"
    if lift >= 1.5:
        return "moderate", "Moderate association"
    return "weak", "Weak association"


# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    """Load CSV files produced by the notebook."""
    rules = pd.read_csv(BASE / "rules_apriori.csv")
    top_prod = pd.read_csv(BASE / "top_products.csv")
    monthly = pd.read_csv(BASE / "monthly_trx.csv")
    ringkasan = (
        pd.read_csv(BASE / "ringkasan.csv") if (BASE / "ringkasan.csv").exists() else None
    )
    top_country = (
        pd.read_csv(BASE / "top_country.csv") if (BASE / "top_country.csv").exists() else None
    )
    return rules, top_prod, monthly, ringkasan, top_country


try:
    rules, top_prod, monthly, ringkasan, top_country = load_data()
except FileNotFoundError as e:
    st.error(
        f"Data file not found: {e.filename}. "
        "Make sure all CSV files are in the same folder as app.py."
    )
    st.stop()


# =====================================================
# DATA PREPARATION
# =====================================================

# A-B and B-A are treated as the same product pair
rules["pair"] = rules.apply(
    lambda r: " | ".join(sorted([str(r["antecedents"]), str(r["consequents"])])),
    axis=1,
)

# Flag rules between variants of the same product series
rules["seri_sama"] = (
    rules["antecedents"].astype(str).str.split().str[:2].str.join(" ")
    == rules["consequents"].astype(str).str.split().str[:2].str.join(" ")
)


# =====================================================
# SIDEBAR
# =====================================================

def sidebar_param(key, title, hint, make_slider, fmt):
    """One compact parameter block: title with live value, short hint, slider."""
    with st.container(key=f"param_{key}"):
        head = st.empty()
        st.markdown(f'<div class="side-hint">{hint}</div>', unsafe_allow_html=True)
        value = make_slider()
        head.markdown(
            f'<div class="param-head"><span class="param-name">{title}</span>'
            f'<span class="param-value">{fmt.format(value)}</span></div>',
            unsafe_allow_html=True,
        )
    return value


with st.sidebar:
    st.markdown(
        '<div class="side-head">'
        '<div class="side-kicker">Controls</div>'
        '<div class="side-title">Filter Parameters</div>'
        '<div class="side-text">Set the minimum thresholds used to screen association rules.</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    sup_lo = math.floor(rules["support"].min() * 1000) / 1000
    sup_hi = max(float(rules["support"].max()), sup_lo + 0.001)
    min_sup = sidebar_param(
        "support", "Support",
        "How often the combination appears across all transactions.",
        lambda: st.slider(
            "Minimum Support", float(sup_lo), float(sup_hi), float(sup_lo), 0.005,
            format="%.3f", label_visibility="collapsed",
        ),
        "{:.3f}",
    )

    min_conf = sidebar_param(
        "confidence", "Confidence",
        "Probability of buying the second product given the first.",
        lambda: st.slider(
            "Minimum Confidence", 0.30, 1.00, 0.50, 0.05,
            format="%.2f", label_visibility="collapsed",
        ),
        "{:.2f}",
    )

    lift_lo = float(math.floor(rules["lift"].min()))
    lift_hi = max(float(math.ceil(rules["lift"].max())), lift_lo + 1.0)
    min_lift = sidebar_param(
        "lift", "Lift",
        "Strength of the link versus random purchases. Above 1 is a positive association.",
        lambda: st.slider(
            "Minimum Lift", lift_lo, lift_hi, lift_lo, 0.5,
            label_visibility="collapsed",
        ),
        "{:.1f}",
    )

    with st.container(key="param_extra"):
        st.markdown(
            '<div class="param-head"><span class="param-name">Additional filter</span></div>',
            unsafe_allow_html=True,
        )
        hide_series = st.checkbox(
            "Hide Same-Series Rules",
            value=False,
            help=(
                "Hides rules between product variants "
                "whose names start with the same two words."
            ),
        )


# =====================================================
# FILTER ASSOCIATION RULES
# =====================================================

mask = (
    (rules["support"] >= min_sup)
    & (rules["confidence"] >= min_conf)
    & (rules["lift"] >= min_lift)
)
if hide_series:
    mask &= ~rules["seri_sama"]

filtered_rules = rules[mask].sort_values(by=["lift", "confidence"], ascending=False)
unique_pairs = filtered_rules.drop_duplicates("pair")
has_rules = len(filtered_rules) > 0


# =====================================================
# HEADER
# =====================================================

st.markdown(
    f"""
<div class="hero">
<div>
<div class="hero-kicker">Online Retail Transaction Analysis</div>
<h1>Market Basket Analysis</h1>
<div class="hero-sub">Association rule mining with the Apriori algorithm</div>
</div>
<div class="hero-filters">
<span class="hero-chip">Support min. <b>{min_sup:.3f}</b></span>
<span class="hero-chip">Confidence min. <b>{min_conf:.2f}</b></span>
<span class="hero-chip">Lift min. <b>{min_lift:.1f}</b></span>
</div>
</div>
""",
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs([
    "Exploratory Data Analysis",
    "Association Rules",
    "Bundling Recommendations",
])


# =====================================================
# TAB 1: EXPLORATORY DATA ANALYSIS
# =====================================================

with tab1:
    st.write("")

    # Summary metrics
    if ringkasan is not None and len(ringkasan) > 0:
        n_cols = min(len(ringkasan), 4)
        tones = ["", "gold", "teal", "navy"]
        cols = st.columns(n_cols, gap="medium")
        for i, (_, r) in enumerate(ringkasan.iterrows()):
            with cols[i % n_cols]:
                st.markdown(
                    kpi(r["metrik"], f"{int(r['nilai']):,}", tone=tones[i % len(tones)]),
                    unsafe_allow_html=True,
                )
            if (i + 1) % n_cols == 0 and (i + 1) < len(ringkasan):
                cols = st.columns(n_cols, gap="medium")
        st.write("")

    # Key findings
    peak_row = monthly.loc[monthly["Jumlah_Transaksi"].idxmax()]
    best_prod = top_prod.sort_values("Jumlah_Transaksi", ascending=False).iloc[0]
    f1, f2, f3 = st.columns(3, gap="medium")
    with f1:
        st.markdown(
            insight(
                "Peak month",
                f"<b>{html.escape(str(peak_row['Bulan']))}</b> recorded the highest volume "
                f"with <b>{int(peak_row['Jumlah_Transaksi']):,}</b> transactions.",
            ),
            unsafe_allow_html=True,
        )
    with f2:
        st.markdown(
            insight(
                "Best-selling product",
                f"<b>{html.escape(str(best_prod['Description']))}</b> appears in "
                f"<b>{int(best_prod['Jumlah_Transaksi']):,}</b> unique transactions.",
            ),
            unsafe_allow_html=True,
        )
    with f3:
        if top_country is not None and len(top_country) > 0:
            tc = top_country.sort_values("Jumlah_Transaksi", ascending=False).iloc[0]
            st.markdown(
                insight(
                    "Leading market",
                    f"<b>{html.escape(str(tc['Country']))}</b> leads with "
                    f"<b>{int(tc['Jumlah_Transaksi']):,}</b> unique transactions.",
                ),
                unsafe_allow_html=True,
            )

    st.write("")

    left, right = st.columns([2, 1], gap="medium")

    with left:
        with card("Monthly Transaction Trend", "Unique transactions per month. The gold marker shows the peak."):
            x = monthly["Bulan"].astype(str)
            y = monthly["Jumlah_Transaksi"].to_numpy()
            fig2, ax2 = plt.subplots(figsize=(8, 4.4))
            ax2.plot(range(len(x)), y, color=BLUE, linewidth=2.2, zorder=3)
            ax2.fill_between(range(len(x)), y, color=BLUE, alpha=0.08, zorder=2)
            ax2.scatter(range(len(x)), y, s=34, color="#FFFFFF", edgecolor=BLUE, linewidth=1.6, zorder=4)
            peak = int(np.argmax(y))
            ax2.scatter([peak], [y[peak]], s=64, color=GOLD, edgecolor="#FFFFFF", linewidth=1.5, zorder=5)
            ax2.annotate(
                f"{y[peak]:,}", (peak, y[peak]), xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=9, fontweight="bold", color=GOLD,
            )
            ax2.set_xticks(range(len(x)))
            ax2.set_xticklabels(x, rotation=45, ha="right")
            ax2.set_ylim(bottom=0)
            ax2.set_ylabel("Number of transactions", fontsize=10)
            style_axes(ax2, "y")
            fig2.tight_layout()
            st.pyplot(fig2, use_container_width=True)
            plt.close(fig2)
            st.caption(
                "Note: December 2011 data is available only until December 9, "
                "which explains the decline in the final month."
            )

    with right:
        if top_country is not None:
            with card("Top 10 Countries", "Ranked by unique transactions."):
                st.markdown(
                    ranked_list(
                        top_country.sort_values("Jumlah_Transaksi", ascending=False),
                        "Country", "Jumlah_Transaksi",
                    ),
                    unsafe_allow_html=True,
                )

    st.write("")

    with card("Top 10 Best-Selling Products", "Ranked by unique transactions. The leading product is highlighted."):
        data = top_prod.sort_values("Jumlah_Transaksi", ascending=True)
        colors = [BLUE_SOFT] * len(data)
        colors[-1] = BLUE
        fig1, ax1 = plt.subplots(figsize=(10, 4.6))
        bars = ax1.barh(data["Description"].astype(str), data["Jumlah_Transaksi"], color=colors, height=0.62)
        vmax = data["Jumlah_Transaksi"].max()
        for b, v in zip(bars, data["Jumlah_Transaksi"]):
            ax1.text(b.get_width() + vmax * 0.01, b.get_y() + b.get_height() / 2,
                     f"{int(v):,}", va="center", fontsize=9, color=MUTED)
        ax1.set_xlim(0, vmax * 1.1)
        ax1.set_xlabel("Number of unique transactions", fontsize=10)
        style_axes(ax1, "x")
        ax1.yaxis.grid(False)
        fig1.tight_layout()
        st.pyplot(fig1, use_container_width=True)
        plt.close(fig1)


# =====================================================
# TAB 2: ASSOCIATION RULES
# =====================================================

with tab2:
    st.write("")

    avg_conf = f"{filtered_rules['confidence'].mean():.1%}" if has_rules else "-"
    max_lift = f"{filtered_rules['lift'].max():.2f}x" if has_rules else "-"

    k = st.columns(4, gap="medium")
    with k[0]:
        st.markdown(kpi("Total Rules", f"{len(filtered_rules):,}", "Rules passing the filters"), unsafe_allow_html=True)
    with k[1]:
        st.markdown(kpi("Unique Product Pairs", f"{len(unique_pairs):,}", "Direction duplicates removed", "gold"), unsafe_allow_html=True)
    with k[2]:
        st.markdown(kpi("Average Confidence", avg_conf, "Across filtered rules", "teal"), unsafe_allow_html=True)
    with k[3]:
        st.markdown(kpi("Highest Lift", max_lift, "Strongest association", "navy"), unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([2, 1], gap="medium")

    with left:
        with card("Support and Confidence Distribution", "Each point is one rule. Darker color indicates higher lift."):
            if has_rules:
                fig3, ax3 = plt.subplots(figsize=(8, 4.6))
                sc = ax3.scatter(
                    filtered_rules["support"], filtered_rules["confidence"],
                    c=filtered_rules["lift"], cmap="Blues", alpha=0.95, s=58,
                    edgecolors=NAVY, linewidths=0.4,
                )
                cbar = fig3.colorbar(sc, ax=ax3)
                cbar.set_label("Lift", fontsize=10, color=MUTED)
                cbar.outline.set_visible(False)
                cbar.ax.tick_params(labelsize=9, length=0)
                ax3.set_xlabel("Support", fontsize=10)
                ax3.set_ylabel("Confidence", fontsize=10)
                style_axes(ax3, "both")
                fig3.tight_layout()
                st.pyplot(fig3, use_container_width=True)
                plt.close(fig3)
            else:
                st.info("No association rules match the selected filter parameters.")

    with right:
        with card("Lift Distribution", "Number of rules by lift value. The dashed line marks the mean."):
            if has_rules:
                fig4, ax4 = plt.subplots(figsize=(4.4, 4.6))
                ax4.hist(
                    filtered_rules["lift"], bins=min(12, max(4, len(filtered_rules))),
                    color=BLUE, edgecolor="#FFFFFF", linewidth=1,
                )
                mean_lift = filtered_rules["lift"].mean()
                ax4.axvline(mean_lift, color=GOLD, linestyle="--", linewidth=1.6)
                ax4.text(mean_lift, ax4.get_ylim()[1] * 0.96, f" mean {mean_lift:.2f}",
                         color=GOLD, fontsize=9, fontweight="bold", va="top")
                ax4.set_xlabel("Lift", fontsize=10)
                ax4.set_ylabel("Number of rules", fontsize=10)
                style_axes(ax4, "y")
                fig4.tight_layout()
                st.pyplot(fig4, use_container_width=True)
                plt.close(fig4)
            else:
                st.info("No data to display.")

    st.write("")

    with card("Association Rules Table", "Sorted by lift, then confidence."):
        kolom = [
            c for c in [
                "antecedents", "consequents", "support",
                "confidence", "lift", "leverage", "conviction",
            ]
            if c in filtered_rules.columns
        ]
        st.dataframe(filtered_rules[kolom], width="stretch", hide_index=True)
        if has_rules:
            st.download_button(
                "Download filtered rules (CSV)",
                data=filtered_rules[kolom].to_csv(index=False).encode("utf-8"),
                file_name="association_rules_filtered.csv",
                mime="text/csv",
            )


# =====================================================
# TAB 3: BUNDLING RECOMMENDATIONS
# =====================================================

with tab3:
    st.write("")

    if len(unique_pairs) == 0:
        st.warning(
            "No recommendations are available. "
            "Adjust the Support, Confidence, or Lift thresholds."
        )
    else:
        top = unique_pairs.iloc[0]
        s1, s2 = st.columns([2, 1], gap="medium")
        with s1:
            st.markdown(
                insight(
                    "Top recommendation",
                    f"Customers who buy <b>{html.escape(str(top['antecedents']))}</b> are likely to also buy "
                    f"<b>{html.escape(str(top['consequents']))}</b> "
                    f"(confidence {top['confidence']:.1%}, lift {top['lift']:.2f}x).",
                ),
                unsafe_allow_html=True,
            )
        with s2:
            st.markdown(
                kpi("Recommendations Shown", f"{min(len(unique_pairs), 10)}", f"From {len(unique_pairs):,} unique pairs"),
                unsafe_allow_html=True,
            )

        st.write("")
        st.caption(
            "One recommendation is displayed for each unique product pair, using the direction "
            "with the highest confidence. Association strength: lift of 3 or more is labeled strong, "
            "1.5 to 3 moderate, and below 1.5 weak. Association rules indicate purchasing patterns, "
            "not causal relationships."
        )

        for i, (_, row) in enumerate(unique_pairs.head(10).iterrows(), start=1):
            tag_cls, tag_text = lift_label(float(row["lift"]))
            conf_pct = min(float(row["confidence"]) * 100, 100)
            st.markdown(
                f"""
<div class="rec">
<div class="rec-rank">{i:02d}</div>
<div><div class="rec-label">Product purchased</div><div class="rec-product">{html.escape(str(row['antecedents']))}</div></div>
<div><div class="rec-label">Frequently purchased together</div><div class="rec-product target">{html.escape(str(row['consequents']))}</div></div>
<div class="rec-metrics">
<div><div class="rec-m-label">Support</div><div class="rec-m-value">{row['support']:.2%}</div></div>
<div><div class="rec-m-label">Confidence</div><div class="rec-m-value">{row['confidence']:.2%}</div></div>
<div><div class="rec-m-label">Lift</div><div class="rec-m-value">{row['lift']:.2f}x</div></div>
</div>
<div class="rec-foot"><div class="rec-bar"><div style="width:{conf_pct:.1f}%;"></div></div><span class="tag {tag_cls}">{tag_text}</span></div>
</div>
""",
                unsafe_allow_html=True,
            )

st.markdown(
    '<div class="footer">Market Basket Analysis. Online Retail dataset, Apriori algorithm.</div>',
    unsafe_allow_html=True,
)
