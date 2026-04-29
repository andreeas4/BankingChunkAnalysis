import streamlit as st
import pandas as pd

# Configurarea paginii (trebuie să fie prima comandă Streamlit)
st.set_page_config(
    page_title="Banking Analytics & Expansion",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Dashboard: Comportament Clienți și Strategie de Extindere")
st.markdown("""
Bun venit în aplicația interactivă dezvoltată pentru analiza portofoliului bancar. 
Folosind meniul din stânga, poți naviga prin cele 3 module principale:
1. 🌍 **Context Macro** - Analiza datelor macroeconomice per țară.
2. 👥 **Analiza Clienți** - Segmentare micro, analiza comportamentului și izolarea clienților VIP.
3. 🤖 **Predicție Extindere** - Modele de Machine Learning pentru detecția riscului de churn și clustering.
""")

st.divider()

# Funcție pentru încărcarea datelor cache-uită pentru performanță
@st.cache_data
def load_data():
    # Citim fișierul generat anterior
    df = pd.read_csv("Data\Master_Dataset.csv")
    return df

try:
    df = load_data()
    st.success("✅ Datele din `Master_Dataset.csv` au fost încărcate cu succes!")
    
    # KPIs la nivel general
    st.subheader("Privire de ansamblu (Global KPIs)")
    col1, col2, col3, col4 = st.columns(4)
    
    # Calculăm valorile pentru KPI
    total_clienti = len(df)
    tari_unice = df['Geography'].nunique()
    
    # În Master_Dataset, Exited e de tip text: 'Client Activ' sau 'Client Pierdut (Churn)'
    nr_churn = len(df[df['Exited'] == 'Client Pierdut (Churn)'])
    rata_churn = (nr_churn / total_clienti) * 100
    sold_mediu = df['Balance'].mean()
    
    col1.metric("👥 Total Clienți", f"{total_clienti:,}")
    col2.metric("🌍 Țări Active", f"{tari_unice}")
    col3.metric("📉 Rata de Churn", f"{rata_churn:.2f} %")
    col4.metric("💰 Sold Mediu (Balance)", f"${sold_mediu:,.2f}")
    
    st.divider()
    
    # Afișarea primelor rânduri din dataset
    st.subheader("Eșantion din Master Dataset")
    st.dataframe(df.head(10), use_container_width=True)
    
except FileNotFoundError:
    st.error("⚠️ Fișierul `Master_Dataset.csv` nu a fost găsit. Te rog asigură-te că fișierul este în același folder cu `Home.py`.")