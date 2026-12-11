import html
import math
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st


# =========================================================
# 1. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="Analisis Keranjang Belanja | Online Retail",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE = Path(__file__).parent

# Palet warna: satu warna aksen utama, sisanya netral
INK = "#1B2A3A"
MUTED = "#6B7A8C"
LINE = "#DDE3EA"
SURFACE = "#FFFFFF"
CANVAS = "#F5F7FA"
ACCENT = "#2F5D8C"
ACCENT_SOFT = "#E8EEF5"


# =========================================================
# 2. TAMPILAN (CSS)
# =========================================================

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');

html, body, .stApp, [class*="css"] {{
    font-family: 'IBM Plex Sans', 'Segoe UI', sans-serif;
    color: {INK};
}}

.stApp {{ background: {CANVAS}; }}

.block-container {{
    padding-top: 2.2rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}}

h1, h2, h3 {{
    color: {INK} !important;
    font-family: 'IBM Plex Sans', 'Segoe UI', sans-serif !important;
    letter-spacing: -0.01em;
}}
h2 {{ font-size: 1.15rem !important; font-weight: 600 !important; }}
h3 {{ font-size: 1rem !important; font-weight: 600 !important; }}

/* Sidebar */
[data-testid="stSidebar"] {{
    background: {SURFACE};
    border-right: 1px solid {LINE};
}}
[data-testid="stSidebar"] .block-container {{
    padding-top: 1.6rem;
}}
.side-title {{
    font-size: 1rem;
    font-weight: 600;
    margin-bottom: 4px;
}}
.side-text {{
    font-size: 0.8rem;
    color: {MUTED};
    line-height: 1.6;
}}
.side-group {{
    font-size: 0.85rem;
    font-weight: 600;
    margin: 18px 0 2px 0;
}}
.side-hint {{
    font-size: 0.75rem;
    color: {MUTED};
    line-height: 1.5;
    margin-bottom: 4px;
}}

/* Tab */
[data-testid="stTabs"] button {{
    font-size: 0.9rem;
    font-weight: 500;
    color: {MUTED};
    padding: 10px 16px;
}}
[data-testid="stTabs"] button[aria-selected="true"] {{
    color: {ACCENT} !important;
    font-weight: 600;
}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
    background-color: {ACCENT} !important;
}}

/* Header halaman */
.page-header {{
    border-bottom: 1px solid {LINE};
    padding-bottom: 16px;
    margin-bottom: 20px;
}}
.page-header h1 {{
    font-size: 1.6rem !important;
    font-weight: 600 !important;
    margin: 0 0 4px 0;
}}
.page-header p {{
    color: {MUTED};
    font-size: 0.9rem;
    margin: 0;
}}

/* Kartu indikator */
.kpi {{
    background: {SURFACE};
    border: 1px solid {LINE};
    border-radius: 6px;
    padding: 16px 18px;
    height: 100%;
    box-sizing: border-box;
}}
.kpi-label {{
    font-size: 0.8rem;
    color: {MUTED};
    margin-bottom: 8px;
}}
.kpi-value {{
    font-size: 1.6rem;
    font-weight: 600;
    color: {INK};
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
}}
.kpi-note {{
    font-size: 0.75rem;
    color: {MUTED};
    margin-top: 6px;
}}

/* Panel grafik dan tabel */
[data-testid="stDataFrame"] {{
    border: 1px solid {LINE};
    border-radius: 6px;
    overflow: hidden;
}}

/* Rekomendasi */
.rec {{
    background: {SURFACE};
    border: 1px solid {LINE};
    border-radius: 6px;
    padding: 16px 20px;
    margin-bottom: 10px;
    display: grid;
    grid-template-columns: 36px minmax(0, 1.4fr) minmax(0, 1.4fr) minmax(0, 1fr);
    gap: 20px;
    align-items: center;
}}
.rec-rank {{
    font-size: 0.95rem;
    font-weight: 600;
    color: {ACCENT};
    font-variant-numeric: tabular-nums;
}}
.rec-field-label {{
    font-size: 0.72rem;
    color: {MUTED};
    margin-bottom: 3px;
}}
.rec-product {{
    font-size: 0.9rem;
    font-weight: 500;
    line-height: 1.45;
    overflow-wrap: anywhere;
}}
.rec-metrics {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
}}
.rec-metric-label {{
    font-size: 0.72rem;
    color: {MUTED};
}}
.rec-metric-value {{
    font-size: 0.95rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}}

@media (max-width: 900px) {{
    .rec {{ grid-template-columns: 1fr; gap: 12px; }}
}}
</style>
""",
    unsafe_allow_html=True,
)


# =========================================================
# 3. GAYA GRAFIK
# =========================================================

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["IBM Plex Sans", "Segoe UI", "DejaVu Sans"],
    "axes.edgecolor": LINE,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": INK,
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
})


def style_axes(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, color=LINE, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9, length=0)


def bar_chart(df, value_col, label_col, xlabel, figsize):
    data = df.sort_values(value_col, ascending=True)
    fig, ax = plt.subplots(figsize=figsize)
    ax.barh(data[label_col].astype(str), data[value_col], color=ACCENT, height=0.65)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel("")
    style_axes(ax, grid_axis="x")
    ax.yaxis.grid(False)
    fig.tight_layout()
    return fig


def card(label, value, note=""):
    note_html = f'<div class="kpi-note">{html.escape(note)}</div>' if note else ""
    return (
        f'<div class="kpi">'
        f'<div class="kpi-label">{html.escape(str(label))}</div>'
        f'<div class="kpi-value">{value}</div>'
        f"{note_html}</div>"
    )


# =========================================================
# 4. HEADER
# =========================================================

st.markdown(
    """
<div class="page-header">
    <h1>Analisis Keranjang Belanja</h1>
    <p>Online Retail Transaction Analysis. Algoritma Apriori dengan kerangka kerja CRISP-DM.</p>
</div>
""",
    unsafe_allow_html=True,
)


# =========================================================
# 5. MEMUAT DATA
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
# 6. PERSIAPAN DATA
# =========================================================

rules["pair"] = rules.apply(
    lambda r: " | ".join(sorted([str(r["antecedents"]), str(r["consequents"])])),
    axis=1,
)

rules["seri_sama"] = (
    rules["antecedents"].astype(str).str.split().str[:2].str.join(" ")
    == rules["consequents"].astype(str).str.split().str[:2].str.join(" ")
)


# =========================================================
# 7. SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="side-title">Parameter analisis</div>
        <div class="side-text">
        Tentukan batas minimum untuk menyaring aturan asosiasi.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    st.markdown(
        '<div class="side-group">Support</div>'
        '<div class="side-hint">Seberapa sering kombinasi produk muncul dalam seluruh transaksi.</div>',
        unsafe_allow_html=True,
    )
    sup_lo = math.floor(rules["support"].min() * 1000) / 1000
    sup_hi = max(float(rules["support"].max()), sup_lo + 0.001)
    min_sup = st.slider(
        "Minimum support",
        min_value=float(sup_lo),
        max_value=float(sup_hi),
        value=float(sup_lo),
        step=0.005,
        format="%.3f",
    )

    st.markdown(
        '<div class="side-group">Confidence</div>'
        '<div class="side-hint">Peluang produk kedua dibeli ketika produk pertama sudah dibeli.</div>',
        unsafe_allow_html=True,
    )
    min_conf = st.slider(
        "Minimum confidence",
        min_value=0.30,
        max_value=1.00,
        value=0.50,
        step=0.05,
        format="%.2f",
    )

    st.markdown(
        '<div class="side-group">Lift</div>'
        '<div class="side-hint">Kekuatan hubungan dibanding pembelian acak. Nilai di atas 1 berarti ada keterkaitan.</div>',
        unsafe_allow_html=True,
    )
    lift_lo = float(math.floor(rules["lift"].min()))
    lift_hi = max(float(math.ceil(rules["lift"].max())), lift_lo + 1.0)
    min_lift = st.slider(
        "Minimum lift",
        min_value=lift_lo,
        max_value=lift_hi,
        value=lift_lo,
        step=0.5,
    )

    st.divider()
    st.markdown('<div class="side-group">Filter tambahan</div>', unsafe_allow_html=True)
    hide_series = st.checkbox(
        "Sembunyikan aturan antarvarian satu seri",
        value=False,
        help=(
            "Menyembunyikan aturan yang antecedent dan consequent-nya "
            "diawali dua kata yang sama."
        ),
    )


# =========================================================
# 8. FILTER ATURAN
# =========================================================

mask = (
    (rules["support"] >= min_sup)
    & (rules["confidence"] >= min_conf)
    & (rules["lift"] >= min_lift)
)
if hide_series:
    mask &= ~rules["seri_sama"]

filtered_rules = rules[mask].sort_values(by=["lift", "confidence"], ascending=False)
unique_pairs = filtered_rules.drop_duplicates("pair")


# =========================================================
# 9. NAVIGASI
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "Analisis data eksploratif",
    "Aturan asosiasi",
    "Rekomendasi bundling",
])


# ---------------------------------------------------------
# Tab 1: Analisis data eksploratif
# ---------------------------------------------------------

with tab1:
    st.subheader("Ringkasan dataset")

    if ringkasan is not None and len(ringkasan) > 0:
        n_cols = min(len(ringkasan), 4)
        cols = st.columns(n_cols, gap="medium")
        for i, (_, r) in enumerate(ringkasan.iterrows()):
            with cols[i % n_cols]:
                st.markdown(
                    card(r["metrik"], f"{int(r['nilai']):,}"),
                    unsafe_allow_html=True,
                )
            if (i + 1) % n_cols == 0 and (i + 1) < len(ringkasan):
                cols = st.columns(n_cols, gap="medium")
    else:
        st.info("File ringkasan.csv belum tersedia.")

    st.write("")
    st.divider()

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.subheader("10 produk paling sering dibeli")
        fig1 = bar_chart(
            top_prod, "Jumlah_Transaksi", "Description",
            "Jumlah transaksi unik", (8, 5),
        )
        st.pyplot(fig1, use_container_width=True)
        plt.close(fig1)

    with col2:
        st.subheader("Tren transaksi bulanan")
        fig2, ax2 = plt.subplots(figsize=(8, 5))
        ax2.plot(
            monthly["Bulan"],
            monthly["Jumlah_Transaksi"],
            marker="o",
            linewidth=2,
            markersize=5,
            color=ACCENT,
            markerfacecolor=SURFACE,
            markeredgewidth=1.8,
        )
        ax2.tick_params(axis="x", rotation=45)
        ax2.set_xlabel("Bulan", fontsize=10)
        ax2.set_ylabel("Jumlah transaksi", fontsize=10)
        style_axes(ax2, grid_axis="y")
        fig2.tight_layout()
        st.pyplot(fig2, use_container_width=True)
        plt.close(fig2)

        st.caption(
            "Data Desember 2011 hanya tersedia hingga 9 Desember, "
            "sehingga terlihat penurunan pada bulan terakhir."
        )

    if top_country is not None:
        st.divider()
        st.subheader("10 negara dengan transaksi terbanyak")
        fig_c = bar_chart(
            top_country, "Jumlah_Transaksi", "Country",
            "Jumlah transaksi unik", (10, 4),
        )
        st.pyplot(fig_c, use_container_width=True)
        plt.close(fig_c)


# ---------------------------------------------------------
# Tab 2: Aturan asosiasi
# ---------------------------------------------------------

with tab2:
    st.subheader("Hasil analisis aturan asosiasi")

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            card(
                "Jumlah aturan asosiasi",
                f"{len(filtered_rules):,}",
                "Aturan yang memenuhi parameter filter",
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            card(
                "Pasangan produk unik",
                f"{len(unique_pairs):,}",
                "Pasangan produk tanpa duplikasi arah",
            ),
            unsafe_allow_html=True,
        )

    st.write("")
    st.divider()

    st.subheader("Tabel aturan asosiasi")

    kolom = [
        c for c in [
            "antecedents", "consequents", "support",
            "confidence", "lift", "leverage", "conviction",
        ]
        if c in filtered_rules.columns
    ]
    st.dataframe(filtered_rules[kolom], width="stretch", hide_index=True)

    st.divider()

    st.subheader("Sebaran support dan confidence")
    st.caption(
        "Setiap titik adalah satu aturan asosiasi. "
        "Gradasi warna menunjukkan nilai lift."
    )

    if len(filtered_rules) > 0:
        fig3, ax3 = plt.subplots(figsize=(10, 5))
        scatter = ax3.scatter(
            filtered_rules["support"],
            filtered_rules["confidence"],
            c=filtered_rules["lift"],
            cmap="Blues",
            alpha=0.9,
            s=60,
            edgecolors=ACCENT,
            linewidths=0.5,
        )
        cbar = fig3.colorbar(scatter, ax=ax3)
        cbar.set_label("Lift", fontsize=10, color=MUTED)
        cbar.outline.set_visible(False)
        cbar.ax.tick_params(labelsize=9, length=0)
        ax3.set_xlabel("Support", fontsize=10)
        ax3.set_ylabel("Confidence", fontsize=10)
        style_axes(ax3, grid_axis="both")
        fig3.tight_layout()
        st.pyplot(fig3, use_container_width=True)
        plt.close(fig3)
    else:
        st.info("Tidak ada aturan asosiasi yang memenuhi parameter filter.")


# ---------------------------------------------------------
# Tab 3: Rekomendasi bundling
# ---------------------------------------------------------

with tab3:
    st.subheader("Rekomendasi cross-selling dan bundling")
    st.caption(
        "Kombinasi produk berdasarkan pola pembelian hasil Algoritma Apriori. "
        "Ditampilkan maksimal 10 pasangan unik, diurutkan menurut lift dan "
        "confidence, dengan arah aturan yang memiliki confidence tertinggi."
    )
    st.divider()

    if len(unique_pairs) == 0:
        st.warning(
            "Belum ada rekomendasi yang memenuhi kriteria. "
            "Sesuaikan nilai support, confidence, atau lift pada panel samping."
        )
    else:
        for i, (_, row) in enumerate(unique_pairs.head(10).iterrows(), start=1):
            antecedent = html.escape(str(row["antecedents"]))
            consequent = html.escape(str(row["consequents"]))

            st.markdown(
                f"""
<div class="rec">
<div class="rec-rank">{i}</div>
<div>
<div class="rec-field-label">Produk yang dibeli</div>
<div class="rec-product">{antecedent}</div>
</div>
<div>
<div class="rec-field-label">Cenderung dibeli bersamaan</div>
<div class="rec-product">{consequent}</div>
</div>
<div class="rec-metrics">
<div><div class="rec-metric-label">Support</div><div class="rec-metric-value">{row['support']:.2%}</div></div>
<div><div class="rec-metric-label">Confidence</div><div class="rec-metric-value">{row['confidence']:.2%}</div></div>
<div><div class="rec-metric-label">Lift</div><div class="rec-metric-value">{row['lift']:.2f}x</div></div>
</div>
</div>
""",
                unsafe_allow_html=True,
            )
