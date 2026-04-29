import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# Configurare pagină pe tot ecranul
st.set_page_config(page_title="Analiză Strategică Clienți", page_icon="👥", layout="wide")

st.title("👥 Analiză Comportamentală Integrată (Micro + Macro)")
st.markdown("""
Această pagină corelează datele interne ale băncii cu contextul economic global. 
Am integrat datele de la **World Bank** și **GDP** pentru a oferi o imagine completă asupra portofoliului.
""")

# Încărcarea celor 3 surse de date
@st.cache_data
def load_all_data():
    df_micro = pd.read_csv("Data\Master_Dataset.csv")
    df_wb = pd.read_csv("Data\Date_Macro_WorldBank.csv")
    df_gdp = pd.read_csv("Data\Date_Macro_GDP.csv")
    return df_micro, df_wb, df_gdp

try:
    df, df_wb, df_gdp = load_all_data()
    
    # -------------------------------------------------------------
    # PRELUCRARE DATE
    # -------------------------------------------------------------
    mapping_tari = {"Franta": "France", "Germania": "Germany", "Spania": "Spain"}
    df['Country_EN'] = df['Geography'].map(mapping_tari)
    df['Status Client'] = df['Exited'] 
    df['Churn_Numeric'] = df['Exited'].apply(lambda x: 1 if x == 'Client Pierdut (Churn)' else 0)

    # Statistici per țară pentru Bubble Chart
    df_stats_tari = df.groupby('Country_EN').agg(
        Rata_Churn=('Churn_Numeric', 'mean'),
        Clienti_Total=('CustomerId', 'count'),
        Sold_Mediu=('Balance', 'mean')
    ).reset_index()
    df_stats_tari['Rata_Churn'] *= 100
    df_macro_micro = df_stats_tari.merge(df_gdp, left_on='Country_EN', right_on='Country_Name')

    # -------------------------------------------------------------
    # 1. CORELAȚIA MACRO: CHURN VS GDP
    # -------------------------------------------------------------
    st.header("1. Relația dintre Prosperitatea Țării (GDP) și Fidelitate")
    fig_macro = px.scatter(
        df_macro_micro, 
        x="GDP_2017", y="Rata_Churn",
        size="Clienti_Total", color="Country_EN",
        hover_name="Country_EN", text="Country_EN",
        labels={"GDP_2017": "GDP per Capita ($)", "Rata_Churn": "Rata de Churn (%)"},
        title="Unde pierdem cei mai mulți clienți în funcție de economia țării?",
        size_max=80
    )
    fig_macro.update_layout(height=500)
    st.plotly_chart(fig_macro, use_container_width=True)

    st.divider()

    # -------------------------------------------------------------
    # 2. SUNBURST - DISTRIBUȚIA VALORII (BALANCE)
    # -------------------------------------------------------------
    st.header("2. Hartă Ierarhică: Concentrarea Capitalului")
    st.markdown("Cum este distribuit soldul total (Balance) în funcție de demografie și loialitate.")
    
    # Simplificăm denumirile pentru a nu fi obositor vizual
    df_sunburst = df.copy()
    df_sunburst['Status Client'] = df_sunburst['Status Client'].replace({
        'Client Pierdut (Churn)': 'Churn',
        'Client Activ': 'Activ'
    })
    
    fig_sun = px.sunburst(
        df_sunburst, 
        path=['Geography', 'Gender', 'Status Client'], 
        values='Balance',
        color='Geography', # Culori diferite pentru țări
        color_discrete_sequence=px.colors.qualitative.Pastel # Paletă pastelată
    )
    
    fig_sun.update_traces(textinfo='label+percent entry')
    fig_sun.update_layout(height=600, margin=dict(t=10, l=10, r=10, b=10))
    
    st.plotly_chart(fig_sun, use_container_width=True)
    
    with st.expander("🔍 Insight subtil: Concentrarea Riscului"):
        st.write("""
            Dacă privești segmentele exterioare (cele roșii), vei observa că **Germania** are cea mai mare 
            proporție de capital 'în risc' (Churn) comparativ cu Franța sau Spania. Deși Franța are mai mulți clienți, 
            Germania este segmentul unde pierderile financiare sunt cele mai concentrate pe cap de locuitor.
        """)

    st.divider()

    # -------------------------------------------------------------
    # 3. HEATMAP: CORELAȚIA TUTUROR FACTORILOR
    # -------------------------------------------------------------
    st.header("3. Heatmap: Corelația Variabilelor Numerice")
    st.markdown("Acest grafic ne arată ce variabile sunt puternic legate între ele. Cu cât culoarea e mai caldă (sau valoarea mai apropiată de 1 sau -1), cu atât legătura e mai puternică.")
    
    # Selectăm doar coloanele numerice pentru heatmap
    numeric_cols = df.select_dtypes(include=[np.number]).drop(columns=['RowNumber', 'CustomerId'], errors='ignore')
    corr_matrix = numeric_cols.corr()
    
    fig_heatmap = px.imshow(
        corr_matrix, 
        text_auto=".2f", 
        aspect="auto", 
        color_continuous_scale="RdBu_r",
        title="Matricea de Corelație"
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

    st.divider()
    # -------------------------------------------------------------
    # 4. ANALIZA VÂRSTEI (FACTOR PRINCIPAL DE Risc) - NOU!
    # -------------------------------------------------------------
    st.header("4. Analiza Vârstei: Cel Mai Puternic Factor de Risc")
    st.markdown("Analizele de corelație au demonstrat că **Vârsta** este variabila cu cel mai mare impact asupra deciziei de a părăsi banca. Să explorăm detaliat acest fenomen.")

    # Creăm categorii/grupe de vârstă folosind pd.cut
    bins = [18, 30, 40, 50, 60, 100]
    labels = ['18-30 ani', '31-40 ani', '41-50 ani', '51-60 ani', '60+ ani']
    df['Grup_Varsta'] = pd.cut(df['Age'], bins=bins, labels=labels, right=False)

    # Agregăm datele pentru a calcula procente per grupă
    df_age_churn = df.groupby('Grup_Varsta', observed=False).agg(
        Total_Clienti=('CustomerId', 'count'),
        Clienti_Pierduti=('Churn_Numeric', 'sum')
    ).reset_index()
    
    # Calculăm rata de churn per grupă
    df_age_churn['Rata_Churn_Procent'] = (df_age_churn['Clienti_Pierduti'] / df_age_churn['Total_Clienti'] * 100).fillna(0)

    # Afișăm KPIs rapizi pe baza vârstei
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Vârsta Medie (Clienți Activi)", f"{df[df['Churn_Numeric']==0]['Age'].mean():.1f} ani")
    c2.metric("Vârsta Medie (Clienți Pierduți)", f"{df[df['Churn_Numeric']==1]['Age'].mean():.1f} ani")
    
    grupa_risc = df_age_churn.loc[df_age_churn['Rata_Churn_Procent'].idxmax()]
    c3.metric("Grupa de Risc Maxim", f"{grupa_risc['Grup_Varsta']}")
    c4.metric("Rată Churn la Risc Maxim", f"{grupa_risc['Rata_Churn_Procent']:.1f}%", delta="Critic", delta_color="inverse")

    # SUB-SECȚIUNE: GRAFICE VÂRSTĂ
    tab1, tab2 = st.tabs(["📊 Probabilitate Churn (Bar Chart %)", "📈 Distribuție Densitate (Histogramă)"])

    with tab1:
        st.markdown("**Care grupe de vârstă au cea mai mare predispoziție să plece?** Culoarea mai închisă indică un risc mai sever.")
        fig_age_bar = px.bar(
            df_age_churn, 
            x='Grup_Varsta', 
            y='Rata_Churn_Procent',
            text_auto='.1f',
            title='Probabilitatea de Pierdere a Clientului (%) în Funcție de Vârstă',
            labels={'Grup_Varsta': 'Grupă de Vârstă', 'Rata_Churn_Procent': 'Rata de Churn (%)'},
            color='Rata_Churn_Procent',
            color_continuous_scale='Reds' # Folosim nuanțe de roșu pentru a accentua "pericolul"
        )
        fig_age_bar.update_traces(textposition='outside')
        fig_age_bar.update_layout(height=500)
        st.plotly_chart(fig_age_bar, use_container_width=True)
        
    with tab2:
        st.markdown("**Suprapunerea exactă:** Vezi câți clienți activi vs pierduți avem la fiecare vârstă exactă.")
        fig_age_hist = px.histogram(
            df, 
            x="Age", 
            color="Status Client",
            nbins=40,
            marginal="violin", # Un mini-violin plot deasupra pentru a vedea distribuția gaussiană
            barmode="overlay",
            opacity=0.75,
            title="Distribuția Vârstei: Retenție vs. Abandon",
            color_discrete_map={"Client Activ": "#2ecc71", "Client Pierdut (Churn)": "#e74c3c"}
        )
        fig_age_hist.update_layout(height=600)
        st.plotly_chart(fig_age_hist, use_container_width=True)

    # SECȚIUNE DEDICATĂ INSIGHT-URILOR
    st.markdown("""
        <div style="background-color: #f0f4f8; padding: 20px; border-radius: 10px; border-left: 5px solid #1e3d59; margin-top: 20px;">
            <h4 style="color: #1e3d59; margin-top: 0;">🧠 Key Insights & Business Recommendations</h4>
            <ul style="color: #2c3e50;">
                <li><b>Fenomenul "Punctului de Inflexiune":</b> Observăm că probabilitatea de churn crește exponențial după vârsta de 40 de ani, atingând un vârf critic între <b>50 și 60 de ani</b>.</li>
                <li><b>Stabilitatea Tinerilor:</b> Clienții sub 35 de ani prezintă cea mai mare rată de retenție, fiind un segment ideal pentru produse de creditare pe termen lung (ipotecare).</li>
                <li><b>Risc de Capital:</b> Deoarece clienții maturi (45+) tind să aibă solduri mai mari (Balance), pierderea lor are un impact disproporționat asupra lichidității băncii.</li>
                <li><b>Acțiune Recomandată:</b> Implementarea unui program de loialitate tip "Premier" sau "Silver" pentru segmentul 45-55 ani, cu beneficii personalizate pentru a contracara ofertele concurenței în faza de maturitate financiară.</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

    st.divider()

    # -------------------------------------------------------------
    # 4. TABEL DE SINTEZĂ 
    # -------------------------------------------------------------
    with st.expander("🔍 Vezi Sinteza Tabelară Micro-Macro"):
        st.write("Date agregate care combină comportamentul băncii cu indicatorii de dezvoltare (World Bank).")
        st.dataframe(df_macro_micro.style.format({'Rata_Churn': '{:.2f}%', 'GDP_2017': '${:,.0f}'}), use_container_width=True)

    st.divider()

   

except FileNotFoundError:
    st.error("⚠️ Asigură-te că fișierele Master_Dataset.csv, Date_Macro_WorldBank.csv și Date_Macro_GDP.csv sunt prezente.")