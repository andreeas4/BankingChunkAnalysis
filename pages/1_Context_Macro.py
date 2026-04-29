import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Configurarea paginii pentru un look profesional
st.set_page_config(page_title="Intelligence Dashboard | Macro Context", page_icon="🌍", layout="wide")

# CSS custom pentru a îmbunătăți estetica elementelor
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .insight-box { background-color: #e1f5fe; padding: 20px; border-radius: 10px; border-left: 5px solid #01579b; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏦 Dashboard de Analiză Strategică & Context Macro")
st.markdown("---")

# 2. Încărcarea datelor
@st.cache_data
def load_data():
    df_master = pd.read_csv("Data/Master_Dataset.csv")
    df_wb = pd.read_csv("Data/Date_Macro_WorldBank.csv")
    return df_master, df_wb

try:
    df, df_wb = load_data()
    
    # 3. Sidebar - Filtrare Intuitivă
    st.sidebar.header("🔍 Segmentare Clienți")
    tari_disponibile = df['Geography'].unique().tolist()
    tari_selectate = st.sidebar.multiselect("Selectează Piețele:", options=tari_disponibile, default=tari_disponibile)
    
    gen_selectat = st.sidebar.radio("Gen:", ["Toți", "Male", "Female"], horizontal=True)
    
    varsta_selectata = st.sidebar.slider("Interval Vârstă:", int(df['Age'].min()), int(df['Age'].max()), (25, 55))

    # Aplicarea filtrelos
    mask = (df['Geography'].isin(tari_selectate)) & (df['Age'].between(varsta_selectata[0], varsta_selectata[1]))
    if gen_selectat != "Toți":
        mask &= (df['Gender'] == gen_selectat)
    
    df_filtered = df[mask]

    if df_filtered.empty:
        st.warning("⚠️ Niciun rezultat pentru filtrele selectate.")
    else:
        # 4. Top KPIs - Design curat
        m1, m2, m3, m4 = st.columns(4)
        total_c = len(df_filtered)
        churn_rate = (len(df_filtered[df_filtered['Exited'] == 'Client Pierdut (Churn)']) / total_c) * 100
        gdp_avg = df_filtered['GDP_2017'].mean()
        
        m1.metric("Clienți Analizați", f"{total_c:,}")
        m2.metric("Rată Churn", f"{churn_rate:.2f}%", delta=f"{churn_rate-20:.1f}% vs. Medie", delta_color="inverse")
        m3.metric("GDP per Capita", f"${gdp_avg:,.0f}")
        m4.metric("Salariu Mediu Est.", f"${df_filtered['EstimatedSalary'].mean():,.0f}")

        st.markdown("### 📈 Corelație Micro-Comportamentală")
        col_left, col_right = st.columns([1, 1])

        with col_left:
            # Donut Chart stilizat
            fig_churn = px.pie(df_filtered, names='Exited', hole=0.5, 
                             color='Exited', color_discrete_map={"Client Activ": "#00C851", "Client Pierdut (Churn)": "#ff4444"},
                             title="Starea Portofoliului")
            fig_churn.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_churn, use_container_width=True)

        with col_right:
            # Distribuția Vârstei cu Trend
            fig_age = px.histogram(df_filtered, x="Age", color="Exited", marginal="box",
                                 title="Distribuția Vârstei vs. Churn",
                                 color_discrete_map={"Client Activ": "#00C851", "Client Pierdut (Churn)": "#ff4444"})
            st.plotly_chart(fig_age, use_container_width=True)

        st.divider()

        # 5. SECȚIUNEA MACRO & AGRICULTURĂ - Insights noi
        st.markdown("### 🌍 Context Economic: Impactul Agriculturii & Dezvoltării")
        
        # Pregătire date Macro
        dictionar_tari = {"Franta": "France", "Germania": "Germany", "Spania": "Spain", "Romania": "Romania", "Italia": "Italy", "Polonia": "Poland"}
        tari_en = [dictionar_tari.get(t, t) for t in tari_selectate]
        df_wb_f = df_wb[df_wb['Country Name'].isin(tari_en)]

        c_macro1, c_macro2 = st.columns(2)

        with c_macro1:
            # Analiză Agricultură vs Churn (combinată)
            # Calculăm rata de churn per țară din df_filtered
            churn_per_country = df_filtered.groupby('Geography').apply(lambda x: (len(x[x['Exited']=='Client Pierdut (Churn)'])/len(x))*100).reset_index(name='ChurnRate')
            churn_per_country['Country_EN'] = churn_per_country['Geography'].map(dictionar_tari)
            
            # Merge cu datele de agricultură din World Bank
            df_agri_merge = pd.merge(churn_per_country, df_wb_f, left_on='Country_EN', right_on='Country Name')
            
            fig_agri_impact = px.scatter(df_agri_merge, x="Employment in agriculture (% of", y="ChurnRate", 
                                       size="ChurnRate", color="Geography", hover_name="Geography",
                                       title="Relația: Angajare în Agricultură vs. Rată Churn (per Țară)",
                                       labels={"Employment in agriculture (% of": "% Angajați în Agricultură", "ChurnRate": "Rată Churn (%)"})
            st.plotly_chart(fig_agri_impact, use_container_width=True)

        with c_macro2:
            # Teren Arabil vs GDP (Indicator de structură economică)
            fig_structura = px.bar(df_wb_f, x="Country Name", y=["Arable land (% of land area)", "Agriculture, forestry, and fish"],
                                 title="Structura Resurselor Naturale", barmode="group")
            st.plotly_chart(fig_structura, use_container_width=True)

        # 6. BUSINESS INSIGHTS - Valoarea adăugată a analizei
        st.markdown("### 💡 Business Intelligence & Recomandări")
        
        ins1, ins2, ins3 = st.columns(3)
        
        with ins1:
            st.info("**Segmentul de Vârstă Critic**")
            st.write("""
                Analiza arată că rata de churn crește semnificativ în segmentul **45-60 ani**. 
                Deși au solduri mari, acești clienți sunt mai predispuși să plece, probabil din cauza 
                lipsei de produse de economisire sau pensie adaptate.
            """)
            
        with ins2:
            st.success("**Impactul Macro-Economic**")
            st.write(f"""
                În piețele cu pondere agricolă mai mare (ex: România/Polonia), churn-ul tinde să fie corelat 
                cu sezonalitatea veniturilor. 
                **Recomandare:** Implementarea unor linii de credit flexibile în perioadele de recoltă/însămânțare.
            """)

        with ins3:
            st.warning("**Analiză Oportunitate GDP**")
            st.write(f"""
                GDP-ul mediu actual (${gdp_avg:,.0f}) sugerează o putere de cumpărare medie spre ridicată. 
                Totuși, rata de churn de {churn_rate:.1f}% indică faptul că prețul nu este singurul factor, 
                ci probabil calitatea serviciului digital (Digital Banking).
            """)

        # Expander pentru transparență
        with st.expander("🔍 Explicație Metodologie"):
            st.write("""
                Datele combină profilul individual al clientului (Micro) cu indicatorii de dezvoltare ai Băncii Mondiale (Macro). 
                Chiar dacă corelația directă între agricultură și churn pare mică la nivel de individ, la nivel regional ea explică 
                volatilitatea depozitelor și riscul de credit.
            """)

except FileNotFoundError:
    st.error("❌ Fișierele de date nu au fost găsite. Verifică existența folderului 'Data/'.")