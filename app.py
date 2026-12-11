
import math
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Market Basket Analysis | Online Retail",
    layout="wide"
)

# =====================================================
# PROFESSIONAL DASHBOARD STYLE
# =====================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', Arial, sans-serif;
    }

    .stApp {
        background-color: #F5F7FA;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1 {
        color: #243B53 !important;
        font-size: 28px !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }

    h2 {
        color: #243B53 !important;
        font-size: 20px !important;
        font-weight: 600 !important;
    }

    h3 {
        color: #334E68 !important;
        font-size: 16px !important;
        font-weight: 600 !important;
    }

    p, label, span {
        color: #334155;
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 18px 20px;
    }

    [data-testid="stMetricLabel"] {
        color: #64748B !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }

    [data-testid="stMetricValue"] {
        color: #243B53 !important;
        font-size: 26px !important;
        font-weight: 700 !important;
    }

    [data-testid="stTabs"] button {
        color: #64748B;
        font-weight: 500;
        font-size: 14px;
    }

    [data-testid="stTabs"] button[aria-selected="true"] {
        color: #243B53 !important;
        font-weight: 600;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #E2E8F0;
        border-radius: 8px;
    }

    [data-testid="stAlert"] {
        border-radius: 8px;
    }

    div[data-testid="stVerticalBlock"] > div:has(> div.stMarkdown) {
        color: #334155;
    }

    hr {
        border-color: #E2E8F0;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER
# =====================================================

st.title("Market Basket Analysis")

st.markdown(
    "<p style='color:#64748B; font-size:14px; margin-top:-12px;'>"
    "Online Retail Transaction Analysis | "
    "Association Rule Mining using Apriori Algorithm"
    "</p>",
    unsafe_allow_html=True
)

st.divider()

BASE = Path(__file__).parent


# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    """Load CSV hasil pengolahan notebook."""

    rules = pd.read_csv(BASE / "rules_apriori.csv")
    top_prod = pd.read_csv(BASE / "top_products.csv")
    monthly = pd.read_csv(BASE / "monthly_trx.csv")

    ringkasan = (
        pd.read_csv(BASE / "ringkasan.csv")
        if (BASE / "ringkasan.csv").exists()
        else None
    )

    top_country = (
        pd.read_csv(BASE / "top_country.csv")
        if (BASE / "top_country.csv").exists()
        else None
    )

    return rules, top_prod, monthly, ringkasan, top_country


try:
    rules, top_prod, monthly, ringkasan, top_country = load_data()

except FileNotFoundError as e:
    st.error(
        f"File data tidak ditemukan: {e.filename}. "
        "Pastikan seluruh file CSV berada dalam folder yang sama dengan app.py."
    )
    st.stop()


# =====================================================
# DATA PREPARATION
# =====================================================

# Pasangan produk: A-B dan B-A dianggap sama

rules["pair"] = rules.apply(
    lambda r: " | ".join(
        sorted([r["antecedents"], r["consequents"]])
    ),
    axis=1
)

# Penanda aturan antarvarian dalam satu seri produk

rules["seri_sama"] = (
    rules["antecedents"].str.split().str[:2].str.join(" ")
    ==
    rules["consequents"].str.split().str[:2].str.join(" ")
)


# =====================================================
# SIDEBAR FILTER
# =====================================================

st.sidebar.markdown(
    "<h3 style='color:#243B53;'>Filter Parameters</h3>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='color:#64748B; font-size:12px;'>"
    "Atur parameter untuk menyaring association rules."
    "</p>",
    unsafe_allow_html=True
)

st.sidebar.divider()

sup_lo = math.floor(rules["support"].min() * 1000) / 1000

sup_hi = max(
    float(rules["support"].max()),
    sup_lo + 0.001
)

min_sup = st.sidebar.slider(
    "Minimum Support",
    sup_lo,
    sup_hi,
    sup_lo,
    0.005,
    format="%.3f"
)

min_conf = st.sidebar.slider(
    "Minimum Confidence",
    0.30,
    1.00,
    0.50,
    0.05
)

lift_lo = float(math.floor(rules["lift"].min()))

lift_hi = max(
    float(math.ceil(rules["lift"].max())),
    lift_lo + 1.0
)

min_lift = st.sidebar.slider(
    "Minimum Lift",
    lift_lo,
    lift_hi,
    lift_lo,
    0.5
)

st.sidebar.divider()

hide_series = st.sidebar.checkbox(
    "Hide Same-Series Rules",
    value=False,
    help=(
        "Menyembunyikan aturan antarvarian produk "
        "yang diawali dua kata yang sama."
    )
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

filtered_rules = rules[mask].sort_values(
    by=["lift", "confidence"],
    ascending=False
)

unique_pairs = filtered_rules.drop_duplicates("pair")


# =====================================================
# DASHBOARD NAVIGATION
# =====================================================

tab1, tab2, tab3 = st.tabs([
    "Exploratory Data Analysis",
    "Association Rules",
    "Bundling Recommendations"
])


# =====================================================
# TAB 1: EXPLORATORY DATA ANALYSIS
# =====================================================

with tab1:

    st.subheader("Transaction Overview")

    # SUMMARY METRICS

    if ringkasan is not None:

        cols = st.columns(len(ringkasan))

        for c, (_, r) in zip(cols, ringkasan.iterrows()):

            c.metric(
                r["metrik"],
                f"{int(r['nilai']):,}"
            )

    st.divider()

    # TOP PRODUCTS AND MONTHLY TREND

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Top 10 Best-Selling Products")

        fig1, ax1 = plt.subplots(figsize=(8, 5))

        sns.barplot(
            data=top_prod,
            x="Jumlah_Transaksi",
            y="Description",
            hue="Description",
            palette="Blues_r",
            legend=False,
            ax=ax1
        )

        ax1.set_xlabel(
            "Number of Unique Transactions",
            fontsize=10
        )

        ax1.set_ylabel("")

        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)

        ax1.tick_params(axis="both", labelsize=9)

        fig1.tight_layout()

        st.pyplot(fig1)

        plt.close(fig1)

    with col2:

        st.subheader("Monthly Transaction Trend")

        fig2, ax2 = plt.subplots(figsize=(8, 5))

        ax2.plot(
            monthly["Bulan"],
            monthly["Jumlah_Transaksi"],
            marker="o",
            linewidth=2,
            markersize=5,
            color="#3B82A0"
        )

        ax2.tick_params(
            axis="x",
            rotation=45,
            labelsize=9
        )

        ax2.tick_params(
            axis="y",
            labelsize=9
        )

        ax2.set_xlabel(
            "Month",
            fontsize=10
        )

        ax2.set_ylabel(
            "Number of Transactions",
            fontsize=10
        )

        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)

        ax2.grid(
            axis="y",
            linestyle="--",
            alpha=0.3
        )

        fig2.tight_layout()

        st.pyplot(fig2)

        plt.close(fig2)

        st.caption(
            "Note: December 2011 data is available only until December 9, "
            "which explains the decline in the final month."
        )

    # TOP COUNTRIES

    if top_country is not None:

        st.divider()

        st.subheader("Top 10 Countries by Transaction Volume")

        fig_c, ax_c = plt.subplots(figsize=(10, 4))

        sns.barplot(
            data=top_country,
            x="Jumlah_Transaksi",
            y="Country",
            hue="Country",
            palette="Greens_r",
            legend=False,
            ax=ax_c
        )

        ax_c.set_xlabel(
            "Number of Unique Transactions",
            fontsize=10
        )

        ax_c.set_ylabel("")

        ax_c.spines["top"].set_visible(False)
        ax_c.spines["right"].set_visible(False)

        fig_c.tight_layout()

        st.pyplot(fig_c)

        plt.close(fig_c)


# =====================================================
# TAB 2: ASSOCIATION RULES
# =====================================================

with tab2:

    st.subheader("Association Rules Analysis")

    st.markdown(
        f"""
        <p style='color:#64748B; font-size:13px;'>
        Total rules found: <b>{len(filtered_rules):,}</b>
        &nbsp; | &nbsp;
        Unique product pairs: <b>{len(unique_pairs):,}</b>
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # ASSOCIATION RULES TABLE

    kolom = [
        c for c in [
            "antecedents",
            "consequents",
            "support",
            "confidence",
            "lift",
            "leverage",
            "conviction"
        ]
        if c in filtered_rules.columns
    ]

    st.dataframe(
        filtered_rules[kolom],
        width="stretch",
        hide_index=True
    )

    st.divider()

    # SUPPORT VS CONFIDENCE

    st.subheader("Support and Confidence Distribution")

    st.caption(
        "Scatter plot showing the relationship between Support "
        "and Confidence, with Lift represented by color intensity."
    )

    if len(filtered_rules) > 0:

        fig3, ax3 = plt.subplots(figsize=(9, 4.5))

        scatter = ax3.scatter(
            filtered_rules["support"],
            filtered_rules["confidence"],
            c=filtered_rules["lift"],
            cmap="viridis",
            alpha=0.8,
            s=60
        )

        fig3.colorbar(
            scatter,
            ax=ax3,
            label="Lift"
        )

        ax3.set_xlabel("Support")
        ax3.set_ylabel("Confidence")

        ax3.spines["top"].set_visible(False)
        ax3.spines["right"].set_visible(False)

        ax3.grid(
            True,
            linestyle="--",
            alpha=0.3
        )

        fig3.tight_layout()

        st.pyplot(fig3)

        plt.close(fig3)

    else:

        st.info(
            "No association rules match the selected filter parameters."
        )


# =====================================================
# TAB 3: BUNDLING RECOMMENDATIONS
# =====================================================

with tab3:

    st.subheader("Cross-Selling and Bundling Recommendations")

    st.markdown(
        """
        <p style='color:#64748B; font-size:13px;'>
        Product recommendations based on the association rules
        generated by the Apriori algorithm.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    if len(unique_pairs) == 0:

        st.warning(
            "No recommendations are available. "
            "Adjust the Support, Confidence, or Lift thresholds."
        )

    else:

        st.caption(
            "One recommendation is displayed for each unique product pair, "
            "using the direction with the highest confidence. "
            "Association rules indicate purchasing patterns, "
            "not causal relationships."
        )

        st.write("")

        for i, (_, row) in enumerate(
            unique_pairs.head(10).iterrows(),
            start=1
        ):

            with st.container(border=True):

                st.markdown(
                    f"""
                    <p style='color:#64748B; font-size:12px;
                    font-weight:600; margin-bottom:8px;'>
                    RECOMMENDATION {i:02d}
                    </p>
                    """,
                    unsafe_allow_html=True
                )

                st.markdown("**Product Purchased**")

                st.markdown(
                    f"<p style='color:#243B53; font-size:15px;'>"
                    f"{row['antecedents']}</p>",
                    unsafe_allow_html=True
                )

                st.markdown("**Frequently Purchased Together**")

                st.markdown(
                    f"<p style='color:#3B82A0; font-size:15px;"
                    f"font-weight:600;'>"
                    f"{row['consequents']}</p>",
                    unsafe_allow_html=True
                )

                st.divider()

                metric1, metric2, metric3 = st.columns(3)

                metric1.metric(
                    "Support",
                    f"{row['support']:.2%}"
                )

                metric2.metric(
                    "Confidence",
                    f"{row['confidence']:.2%}"
                )

                metric3.metric(
                    "Lift",
                    f"{row['lift']:.2f}x"
                )
