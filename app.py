
import math
import textwrap
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st


# =========================================================
# 1. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Market Basket Analysis | Online Retail",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).parent


# =========================================================
# 2. IDENTITAS VISUAL
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #19324D;
    --blue: #3976B9;
    --teal: #229B91;
    --purple: #7966B3;
    --amber: #D99A3D;
    --red: #C76B72;
    --bg: #F3F6FA;
    --white: #FFFFFF;
    --text: #26384A;
    --muted: #77879A;
    --border: #E3EAF1;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: var(--bg);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: var(--navy) !important;
    font-family: 'Inter', sans-serif !important;
}

h1 {
    font-size: 29px !important;
    font-weight: 800 !important;
    letter-spacing: -0.8px;
}

h2 {
    font-size: 20px !important;
    font-weight: 700 !important;
}

h3 {
    font-size: 16px !important;
    font-weight: 600 !important;
}

p, label, span, div {
    font-family: 'Inter', sans-serif;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    width: 280px !important;
    min-width: 280px !important;
    max-width: 280px !important;
}

section[data-testid="stSidebar"] > div {
    width: 280px !important;
}

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 1.8rem;
    padding-left: 1rem;
    padding-right: 1rem;
}

[data-testid="stSidebar"] h3 {
    color: var(--navy) !important;
}

/* TABS */

[data-testid="stTabs"] {
    background: transparent;
}

[data-testid="stTabs"] button {
    font-size: 13px;
    font-weight: 600;
    color: #718096;
    padding: 12px 18px;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--blue) !important;
    border-bottom-color: var(--blue) !important;
}

/* TABLE */

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
}

/* ALERT */

[data-testid="stAlert"] {
    border-radius: 9px;
}

/* DIVIDER */

.stDivider, hr {
    border-color: var(--border);
}

/* HEADER */

.dashboard-header {
    background: linear-gradient(
        115deg,
        #19324D 0%,
        #28577B 65%,
        #3976B9 100%
    );
    padding: 27px 30px;
    border-radius: 13px;
    margin-bottom: 23px;
    color: white;
}

.dashboard-header h1 {
    color: white !important;
    margin: 0;
    font-size: 27px !important;
}

.dashboard-header p {
    color: #D8E6F2;
    font-size: 13px;
    margin: 8px 0 0 0;
}

/* SECTION LABEL */

.section-label {
    color: #718096;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.1px;
    text-transform: uppercase;
    margin-bottom: 12px;
}

/* KPI CARDS */

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E4EAF1;
    border-radius: 11px;
    padding: 19px 18px 17px 20px;
    min-height: 126px;
    height: 100%;
    position: relative;
    overflow: hidden;
    box-sizing: border-box;
    box-shadow: 0 2px 7px rgba(35, 57, 80, 0.035);
}

.kpi-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 4px;
    height: 100%;
    background: var(--accent);
}

.kpi-label {
    font-size: 11px;
    font-weight: 600;
    color: #78889A;
    margin-bottom: 13px;
    line-height: 1.5;
    min-height: 17px;
    padding-right: 3px;
}

.kpi-value {
    color: var(--navy);
    font-size: clamp(20px, 2vw, 27px);
    font-weight: 800;
    letter-spacing: -0.7px;
    line-height: 1.25;
    overflow-wrap: anywhere;
}

.kpi-description {
    font-size: 10px;
    color: #98A5B3;
    margin-top: 7px;
    line-height: 1.4;
}

/* FILTER PANEL */

.filter-heading {
    color: var(--navy);
    font-size: 17px;
    font-weight: 800;
    margin-bottom: 5px;
}

.filter-description {
    color: #8795A5;
    font-size: 11px;
    line-height: 1.6;
    margin-bottom: 17px;
}

/* PARAMETER GROUP */

.filter-group {
    padding: 10px 12px;
    border-radius: 7px;
    margin-top: 18px;
    margin-bottom: 10px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .5px;
    border-left: 4px solid;
}

.filter-blue {
    background: #EAF1FA;
    border-color: #3976B9;
    color: #28577B;
}

.filter-teal {
    background: #E8F5F3;
    border-color: #229B91;
    color: #18766F;
}

.filter-purple {
    background: #F0EDFA;
    border-color: #7966B3;
    color: #625096;
}

.filter-amber {
    background: #FBF3E6;
    border-color: #D99A3D;
    color: #A87320;
}

/* SLIDER PANEL */

[data-testid="stSidebar"] [data-testid="stSlider"] {
    background: #F7F9FC;
    border: 1px solid #E6ECF2;
    border-radius: 8px;
    padding: 11px 12px 5px 12px;
    margin-bottom: 10px;
}

[data-testid="stSidebar"] [data-testid="stSlider"] label {
    color: #52677D;
    font-size: 11px;
    font-weight: 600;
}

[data-testid="stSidebar"] [role="slider"] {
    border-color: #3976B9;
}

/* CHECKBOX */

[data-testid="stSidebar"] [data-testid="stCheckbox"] {
    background: #FFF8EC;
    border: 1px solid #F0E1C5;
    padding: 10px;
    border-radius: 8px;
}

.stCheckbox label {
    font-size: 11px;
    line-height: 1.5;
}

/* FILTER NOTE */

.filter-note {
    background: linear-gradient(135deg, #EDF4FA, #F5F1FB);
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 12px;
    color: #64788D;
    font-size: 10px;
    line-height: 1.8;
    margin-top: 17px;
}

/* RECOMMENDATION CARD */

.recommendation-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 20px;
    margin-bottom: 14px;
    box-shadow: 0 2px 7px rgba(35, 57, 80, 0.035);
}

.recommendation-number {
    color: var(--blue);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
    margin-bottom: 15px;
}

.recommendation-label {
    color: #8493A3;
    font-size: 10px;
    font-weight: 600;
    margin-bottom: 6px;
    text-transform: uppercase;
    letter-spacing: .5px;
}

.recommendation-product {
    color: var(--navy);
    font-size: 14px;
    font-weight: 600;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.recommendation-product.secondary {
    color: #258E88;
}

.recommendation-metrics {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
    margin-top: 18px;
    padding-top: 15px;
    border-top: 1px solid var(--border);
}

.rec-metric {
    background: #F5F8FB;
    padding: 11px;
    border-radius: 7px;
    min-width: 0;
}

.rec-metric-label {
    font-size: 10px;
    color: #8190A0;
    margin-bottom: 5px;
}

.rec-metric-value {
    font-size: 16px;
    font-weight: 700;
    color: var(--navy);
    overflow-wrap: anywhere;
}

/* RESPONSIVE */

@media (max-width: 700px) {
    .dashboard-header {
        padding: 21px;
    }

    .dashboard-header h1 {
        font-size: 22px !important;
    }

    .kpi-card {
        min-height: 112px;
        padding: 15px;
    }

    .recommendation-metrics {
        gap: 6px;
    }

    .rec-metric {
        padding: 8px;
    }

    .rec-metric-value {
        font-size: 13px;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. HEADER DASHBOARD
# =========================================================

st.markdown("""
<div class="dashboard-header">
    <h1>Analisis Keranjang Belanja</h1>
    <p>
        Online Retail Transaction Analysis
        &nbsp; | &nbsp;
        Algoritma Apriori
        &nbsp; | &nbsp;
        Framework CRISP-DM
    </p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 4. MEMUAT DATA
# =========================================================

@st.cache_data
def load_data():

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


# =========================================================
# 5. PERSIAPAN DATA
# =========================================================

rules["pair"] = rules.apply(
    lambda r: " | ".join(
        sorted([str(r["antecedents"]), str(r["consequents"])])
    ),
    axis=1
)

rules["seri_sama"] = (
    rules["antecedents"].astype(str).str.split().str[:2].str.join(" ")
    ==
    rules["consequents"].astype(str).str.split().str[:2].str.join(" ")
)


# =========================================================
# 6. SIDEBAR FILTER
# =========================================================

st.sidebar.markdown("""
<div class="filter-heading">Parameter Analisis</div>
<div class="filter-description">
Atur nilai minimum untuk menyaring aturan asosiasi
berdasarkan karakteristik transaksi.
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()


# SUPPORT

st.sidebar.markdown(
    '<div class="filter-group filter-blue">01. SUPPORT</div>',
    unsafe_allow_html=True
)

sup_lo = math.floor(rules["support"].min() * 1000) / 1000

sup_hi = max(
    float(rules["support"].max()),
    sup_lo + 0.001
)

min_sup = st.sidebar.slider(
    "Minimum Support",
    min_value=float(sup_lo),
    max_value=float(sup_hi),
    value=float(sup_lo),
    step=0.005,
    format="%.3f"
)


# CONFIDENCE

st.sidebar.markdown(
    '<div class="filter-group filter-teal">02. CONFIDENCE</div>',
    unsafe_allow_html=True
)

min_conf = st.sidebar.slider(
    "Minimum Confidence",
    min_value=0.30,
    max_value=1.00,
    value=0.50,
    step=0.05,
    format="%.2f"
)


# LIFT

st.sidebar.markdown(
    '<div class="filter-group filter-purple">03. LIFT</div>',
    unsafe_allow_html=True
)

lift_lo = float(math.floor(rules["lift"].min()))

lift_hi = max(
    float(math.ceil(rules["lift"].max())),
    lift_lo + 1.0
)

min_lift = st.sidebar.slider(
    "Minimum Lift",
    min_value=lift_lo,
    max_value=lift_hi,
    value=lift_lo,
    step=0.5
)


# FILTER TAMBAHAN

st.sidebar.divider()

st.sidebar.markdown(
    '<div class="filter-group filter-amber">04. FILTER TAMBAHAN</div>',
    unsafe_allow_html=True
)

hide_series = st.sidebar.checkbox(
    "Sembunyikan aturan antarvarian satu seri",
    value=False,
    help=(
        "Menyembunyikan aturan yang antecedent dan consequent-nya "
        "diawali dua kata yang sama."
    )
)

st.sidebar.markdown("""
<div class="filter-note">
<b>Keterangan Parameter</b><br>
Support: Frekuensi kemunculan kombinasi produk.<br>
Confidence: Tingkat kepercayaan aturan asosiasi.<br>
Lift: Kekuatan hubungan antara dua produk.
</div>
""", unsafe_allow_html=True)


# =========================================================
# 7. FILTER ATURAN ASOSIASI
# =========================================================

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


# =========================================================
# 8. NAVIGASI DASHBOARD
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "Analisis Data Eksploratif",
    "Aturan Asosiasi",
    "Rekomendasi Bundling"
])


# =========================================================
# TAB 1: ANALISIS DATA EKSPLORATIF
# =========================================================

with tab1:

    st.subheader("Ringkasan Transaksi")

    st.markdown(
        '<div class="section-label">Indikator Utama Dataset</div>',
        unsafe_allow_html=True
    )

    # KPI CARDS

    if ringkasan is not None and len(ringkasan) > 0:

        colors = [
            "#3976B9",
            "#229B91",
            "#7966B3",
            "#D99A3D",
            "#C76B72",
            "#438FAD"
        ]

        descriptions = [
            "Informasi ringkasan dataset",
            "Informasi ringkasan dataset",
            "Informasi ringkasan dataset",
            "Informasi ringkasan dataset",
            "Informasi ringkasan dataset",
            "Informasi ringkasan dataset"
        ]

        cols = st.columns(
            min(len(ringkasan), 4),
            gap="medium"
        )

        for i, (_, r) in enumerate(ringkasan.iterrows()):

            with cols[i % len(cols)]:

                color = colors[i % len(colors)]

                st.markdown(
                    f"""
                    <div class="kpi-card" style="--accent:{color};">
                        <div class="kpi-label">
                            {r['metrik']}
                        </div>
                        <div class="kpi-value">
                            {int(r['nilai']):,}
                        </div>
                        <div class="kpi-description">
                            {descriptions[i % len(descriptions)]}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    else:
        st.info("File ringkasan.csv belum tersedia.")

    st.write("")
    st.divider()

    # GRAFIK PRODUK DAN TRANSAKSI

    col1, col2 = st.columns(2, gap="large")

    with col1:

        st.subheader("10 Produk Paling Sering Dibeli")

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
            "Jumlah Transaksi Unik",
            fontsize=10
        )

        ax1.set_ylabel("")

        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)

        ax1.tick_params(axis="both", labelsize=9)

        ax1.grid(
            axis="x",
            linestyle="--",
            alpha=0.2
        )

        ax1.set_axisbelow(True)

        fig1.tight_layout()

        st.pyplot(fig1, use_container_width=True)

        plt.close(fig1)

    with col2:

        st.subheader("Tren Transaksi Bulanan")

        fig2, ax2 = plt.subplots(figsize=(8, 5))

        ax2.plot(
            monthly["Bulan"],
            monthly["Jumlah_Transaksi"],
            marker="o",
            linewidth=2.5,
            markersize=5,
            color="#3976B9",
            markerfacecolor="#FFFFFF",
            markeredgewidth=2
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
            "Bulan",
            fontsize=10
        )

        ax2.set_ylabel(
            "Jumlah Transaksi",
            fontsize=10
        )

        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)

        ax2.grid(
            axis="y",
            linestyle="--",
            alpha=0.25
        )

        ax2.set_axisbelow(True)

        fig2.tight_layout()

        st.pyplot(fig2, use_container_width=True)

        plt.close(fig2)

        st.caption(
            "Catatan: Data Desember 2011 hanya tersedia hingga "
            "9 Desember sehingga terlihat penurunan pada bulan terakhir."
        )

    # GRAFIK NEGARA

    if top_country is not None:

        st.divider()

        st.subheader("10 Negara dengan Transaksi Terbanyak")

        fig_c, ax_c = plt.subplots(figsize=(10, 4))

        sns.barplot(
            data=top_country,
            x="Jumlah_Transaksi",
            y="Country",
            hue="Country",
            palette="crest",
            legend=False,
            ax=ax_c
        )

        ax_c.set_xlabel(
            "Jumlah Transaksi Unik",
            fontsize=10
        )

        ax_c.set_ylabel("")

        ax_c.spines["top"].set_visible(False)
        ax_c.spines["right"].set_visible(False)

        ax_c.grid(
            axis="x",
            linestyle="--",
            alpha=0.2
        )

        ax_c.set_axisbelow(True)

        fig_c.tight_layout()

        st.pyplot(fig_c, use_container_width=True)

        plt.close(fig_c)


# =========================================================
# TAB 2: ATURAN ASOSIASI
# =========================================================

with tab2:

    st.subheader("Hasil Analisis Aturan Asosiasi")

    # RINGKASAN HASIL FILTER

    c1, c2 = st.columns(2, gap="medium")

    with c1:

        st.markdown(
            f"""
            <div class="kpi-card" style="--accent:#3976B9;">
                <div class="kpi-label">Jumlah Aturan Asosiasi</div>
                <div class="kpi-value">{len(filtered_rules):,}</div>
                <div class="kpi-description">
                    Aturan yang memenuhi parameter filter
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:

        st.markdown(
            f"""
            <div class="kpi-card" style="--accent:#229B91;">
                <div class="kpi-label">Pasangan Produk Unik</div>
                <div class="kpi-value">{len(unique_pairs):,}</div>
                <div class="kpi-description">
                    Pasangan produk tanpa duplikasi arah
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    st.divider()

    # TABEL ATURAN ASOSIASI

    st.subheader("Tabel Aturan Asosiasi")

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

    # SCATTER PLOT

    st.subheader("Sebaran Support dan Confidence")

    st.caption(
        "Hubungan antara Support dan Confidence. "
        "Gradasi warna menunjukkan nilai Lift pada setiap aturan asosiasi."
    )

    if len(filtered_rules) > 0:

        fig3, ax3 = plt.subplots(figsize=(10, 5))

        scatter = ax3.scatter(
            filtered_rules["support"],
            filtered_rules["confidence"],
            c=filtered_rules["lift"],
            cmap="viridis",
            alpha=0.8,
            s=65,
            edgecolors="white",
            linewidths=0.5
        )

        cbar = fig3.colorbar(
            scatter,
            ax=ax3
        )

        cbar.set_label(
            "Nilai Lift",
            fontsize=10
        )

        ax3.set_xlabel("Support", fontsize=10)
        ax3.set_ylabel("Confidence", fontsize=10)

        ax3.spines["top"].set_visible(False)
        ax3.spines["right"].set_visible(False)

        ax3.grid(
            True,
            linestyle="--",
            alpha=0.25
        )

        ax3.set_axisbelow(True)

        fig3.tight_layout()

        st.pyplot(fig3, use_container_width=True)

        plt.close(fig3)

    else:

        st.info(
            "Tidak terdapat aturan asosiasi yang memenuhi parameter filter."
        )


# =========================================================
# TAB 3: REKOMENDASI BUNDLING
# =========================================================

with tab3:

    st.subheader("Rekomendasi Cross-Selling dan Bundling")

    st.markdown(
        """
        <p style="color:#77879A; font-size:13px; line-height:1.7;">
        Rekomendasi kombinasi produk berdasarkan pola pembelian
        yang ditemukan melalui Algoritma Apriori.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    if len(unique_pairs) == 0:

        st.warning(
            "Belum terdapat rekomendasi yang memenuhi kriteria. "
            "Silakan sesuaikan nilai Support, Confidence, atau Lift."
        )

    else:

        st.caption(
            "Ditampilkan maksimal 10 pasangan produk unik berdasarkan "
            "urutan nilai Lift dan Confidence. Setiap pasangan menggunakan "
            "arah aturan dengan Confidence tertinggi."
        )

        st.write("")

        for i, (_, row) in enumerate(
            unique_pairs.head(10).iterrows(),
            start=1
        ):

            recommendation_html = f"""
            <div class="recommendation-card">

                <div class="recommendation-number">
                    REKOMENDASI {i:02d}
                </div>

                <div class="recommendation-label">
                    Produk yang Dibeli
                </div>

                <div class="recommendation-product">
                    {row['antecedents']}
                </div>

                <div style="margin-top:15px;"></div>

                <div class="recommendation-label">
                    Produk yang Cenderung Dibeli Bersamaan
                </div>

                <div class="recommendation-product secondary">
                    {row['consequents']}
                </div>

                <div class="recommendation-metrics">

                    <div class="rec-metric">
                        <div class="rec-metric-label">
                            Support
                        </div>
                        <div class="rec-metric-value">
                            {row['support']:.2%}
                        </div>
                    </div>

                    <div class="rec-metric">
                        <div class="rec-metric-label">
                            Confidence
                        </div>
                        <div class="rec-metric-value">
                            {row['confidence']:.2%}
                        </div>
                    </div>

                    <div class="rec-metric">
                        <div class="rec-metric-label">
                            Lift
                        </div>
                        <div class="rec-metric-value">
                            {row['lift']:.2f}x
                        </div>
                    </div>

                </div>

            </div>
            """

            st.markdown(
                textwrap.dedent(recommendation_html),
                unsafe_allow_html=True
            )
