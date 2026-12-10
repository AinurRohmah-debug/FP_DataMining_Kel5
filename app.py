import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Market Basket Analysis - Online Retail", layout="wide")

st.title("🛒 Market Basket Analysis: Dataset Online Retail")
st.markdown("Analisis Association Rules menggunakan **Algoritma Apriori** (Framework CRISP-DM)")

@st.cache_data
def load_data():
    rules = pd.read_csv("rules_apriori.csv")
    top_prod = pd.read_csv("top_products.csv")
    monthly = pd.read_csv("monthly_trx.csv")
    return rules, top_prod, monthly

rules, top_prod, monthly = load_data()

# Sidebar Filter
st.sidebar.header("⚙️ Filter Parameter Aturan")
min_conf = st.sidebar.slider("Minimum Confidence", 0.30, 1.00, 0.50, 0.05)
min_lift = st.sidebar.slider("Minimum Lift", 1.0, float(rules["lift"].max()), 1.5, 0.1)

filtered_rules = rules[
    (rules["confidence"] >= min_conf) & (rules["lift"] >= min_lift)
].sort_values(by=["lift", "confidence"], ascending=False)

# Menu Tab
tab1, tab2, tab3 = st.tabs(["📊 Exploratory Data Analysis (EDA)", "🔗 Association Rules", "💡 Rekomendasi Bundling"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Top 10 Produk Paling Sering Dibeli")
        fig1, ax1 = plt.subplots(figsize=(8, 5))
        sns.barplot(data=top_prod, x="Jumlah_Transaksi", y="Description", palette="Blues_r", ax=ax1)
        ax1.set_xlabel("Jumlah Transaksi Unik")
        ax1.set_ylabel("")
        st.pyplot(fig1)

    with col2:
        st.subheader("Tren Transaksi Bulanan (2010–2011)")
        fig2, ax2 = plt.subplots(figsize=(8, 5))
        ax2.plot(monthly["Bulan"], monthly["Jumlah_Transaksi"], marker="o", linewidth=2, color="#1f77b4")
        plt.xticks(rotation=45)
        ax2.set_xlabel("Bulan")
        ax2.set_ylabel("Jumlah Transaksi")
        st.pyplot(fig2)

with tab2:
    st.subheader(f"Daftar Aturan Asosiasi (Ditemukan: {len(filtered_rules)} aturan)")
    st.dataframe(
        filtered_rules[["antecedents", "consequents", "support", "confidence", "lift"]],
        use_container_width=True
    )

    st.subheader("Sebaran Support vs Confidence (Warna = Lift)")
    fig3, ax3 = plt.subplots(figsize=(9, 4.5))
    scatter = ax3.scatter(
        filtered_rules["support"],
        filtered_rules["confidence"],
        c=filtered_rules["lift"],
        cmap="viridis",
        alpha=0.8,
        s=60
    )
    plt.colorbar(scatter, label="Lift")
    ax3.set_xlabel("Support")
    ax3.set_ylabel("Confidence")
    ax3.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig3)

with tab3:
    st.subheader("Rekomendasi Strategi Cross-Selling & Bundling")
    if len(filtered_rules) == 0:
        st.warning("Tidak ada aturan yang memenuhi filter. Turunkan batas Confidence atau Lift di panel kiri.")
    else:
        for _, row in filtered_rules.head(10).iterrows():
            st.success(
                f"**Jika pelanggan membeli:** `{row['antecedents']}`  \n"
                f"**Maka rekomendasikan:** `{row['consequents']}`  \n"
                f"*(Support: {row['support']:.2%} | Confidence: {row['confidence']:.2%} | Lift: {row['lift']:.2f}x)*"
            )