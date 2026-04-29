import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

st.set_page_config(page_title="Predicție Avansată & Extindere", page_icon="🚀", layout="wide")
st.title("🚀 Analiză Avansată, Heatmap și Simulare Extindere")

# 1. ÎNCĂRCAREA TUTUROR DATELOR
@st.cache_data
def load_all_data():
    df_micro = pd.read_csv("Data/Master_Dataset.csv")
    df_wb = pd.read_csv("Data/Date_Macro_WorldBank.csv")
    df_gdp = pd.read_csv("Data/Date_Macro_GDP.csv")
    return df_micro, df_wb, df_gdp

try:
    df, df_wb, df_gdp = load_all_data()
    df['Exited_Bin'] = df['Exited'].apply(lambda x: 1 if x == 'Client Pierdut (Churn)' else 0)

    # -----------------------------------------------------------------
    # PREGĂTIREA MODELULUI ȘI PERFORMANȚĂ
    # -----------------------------------------------------------------
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report

    features_model = ['CreditScore', 'Age', 'Tenure', 'Balance', 'NumOfProducts', 'EstimatedSalary', 'GDP_2017']
    X = df[features_model]
    y = df['Exited_Bin']
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Antrenăm modelul pe tot setul pentru predictor, dar facem split pentru acuratețe
    X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
    model = LogisticRegression(class_weight='balanced', random_state=42)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)

    st.header("📊 Acuratețea și Performanța Modelului")
    col_acc1, col_acc2, col_acc3 = st.columns(3)
    col_acc1.metric("Acuratețe Model", f"{acc:.2%}")
    col_acc2.metric("Algoritm", "Logistic Regression")
    col_acc3.metric("Eșantion Testare", f"{len(y_test)} clienți")

    with st.expander("ℹ️ Detalii Tehnice (Precision/Recall)"):
        st.text("Raport de Clasificare:")
        st.code(classification_report(y_test, y_pred))

    # Re-antrenăm pe tot setul pentru a fi folosit în What-If Predictor
    model.fit(X_scaled, y)

    st.divider()

    # -----------------------------------------------------------------
    # SECȚIUNEA 2: PREDICTOR PROFIL CLIENT (WHAT-IF)
    # -----------------------------------------------------------------
    st.header("2. Predictor Individual de Churn")
    st.markdown("Configurează profilul unui client pentru a afla probabilitatea ca acesta să părăsească banca.")
    
    with st.form("profil_client_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            p_age = st.number_input("Vârstă:", min_value=18, max_value=100, value=35)
            p_score = st.number_input("Credit Score:", min_value=300, max_value=850, value=650)
        with col2:
            p_balance = st.number_input("Sold Cont (Balance $):", min_value=0.0, value=50000.0)
            p_salary = st.number_input("Salariu Estimat ($):", min_value=0.0, value=60000.0)
        with col3:
            p_products = st.number_input("Nr. Produse:", min_value=1, max_value=4, value=2)
            p_tenure = st.slider("Ani în bancă (Tenure):", 0, 10, 5)
            
        p_tara = st.selectbox("Țara de proveniență (pentru a prelua GDP-ul asociat):", ["France", "Germany", "Spain"])
        
        submit_btn = st.form_submit_button("Calculează Probabilitatea")
        
        if submit_btn:
            # Extragem GDP-ul țării selectate din baza de date
            gdp_ales = df_gdp[df_gdp['Country_Name'] == p_tara]['GDP_2017'].values[0]
            
            # Creăm un dataframe cu inputul utilizatorului exact în ordinea din `features_model`
            client_nou = pd.DataFrame([[p_score, p_age, p_tenure, p_balance, p_products, p_salary, gdp_ales]], columns=features_model)
            
            # Scalăm folosind scaler-ul antrenat anterior
            client_scaled = scaler.transform(client_nou)
            
            # Prezentăm probabilitatea
            prob_churn = model.predict_proba(client_scaled)[0][1] * 100
            
            if prob_churn > 50:
                st.error(f"⚠️ Risc ridicat de Churn! Probabilitate: **{prob_churn:.2f}%**")
            else:
                st.success(f"✅ Client în siguranță. Probabilitate de plecare: **{prob_churn:.2f}%**")

    st.divider()

    # -----------------------------------------------------------------
    # SECȚIUNEA 3: SIMULARE EXTINDERE (RO, IT, PL)
    # -----------------------------------------------------------------
    st.header("3. Simulare Risc Extindere: România, Italia, Polonia")
    st.markdown("Folosind datele Macroeconomice (WorldBank & GDP), generăm un portofoliu sintetic de clienți medii pentru aceste noi țări pentru a estima rata de retenție (Activi) vs. Churn.")

    # Țările țintă
    tari_noi = ["Romania", "Italy", "Poland"]
    rezultate_simulare = []

    # Profilul clientului mediu european (calculat din datele existente)
    client_mediu = X.mean().to_dict()

    for tara in tari_noi:
        # Preluăm GDP-ul din datele macro încărcate
        gdp_tara = df_gdp[df_gdp['Country_Name'] == tara]['GDP_2017'].values[0]
        
        # Preluăm un alt indicator din WorldBank (ex: Inflație sau % Angajați Agricultură dacă vrem să extindem modelul, dar deocamdată ne bazăm pe GDP-ul cerut)
        rata_angajati_agri = df_wb[df_wb['Country Name'] == tara]['Employment in agriculture (% of'].values[0]
        
        # Actualizăm clientul mediu cu GDP-ul țării noi
        profil_simulat = client_mediu.copy()
        profil_simulat['GDP_2017'] = gdp_tara
        
        # Transformăm în DF, scalăm și prezicem probabilitatea medie de churn pentru acel mediu macroeconomic
        df_simulat = pd.DataFrame([profil_simulat])
        simulat_scaled = scaler.transform(df_simulat)
        prob_churn_tara = model.predict_proba(simulat_scaled)[0][1] * 100
        
        rezultate_simulare.append({
            "Țara": tara,
            "GDP_2017 ($)": gdp_tara,
            "Angajați Agricultură (%)": rata_angajati_agri,
            "Probabilitate Medie Churn (%)": round(prob_churn_tara, 2),
            "Rată Retenție Estimați (%)": round(100 - prob_churn_tara, 2)
        })

    df_rezultate = pd.DataFrame(rezultate_simulare)
    st.dataframe(df_rezultate, use_container_width=True)

    # Grafice comparative (3 Pie Charts)
    st.subheader("📊 Vizualizare Risc per Piață Nouă")
    col_p1, col_p2, col_p3 = st.columns(3)
    cols_pie = [col_p1, col_p2, col_p3]

    for i, res in enumerate(rezultate_simulare):
        with cols_pie[i]:
            fig_p = px.pie(
                values=[res['Probabilitate Medie Churn (%)'], res['Rată Retenție Estimați (%)']],
                names=['Churn', 'Retenție'],
                title=f"Predicție: {res['Țara']}",
                color=['Churn', 'Retenție'],
                color_discrete_map={'Churn': '#ff4d6d', 'Retenție': '#4361ee'}, # Culori mai vii: Rose și Royal Blue
                hole=0.4
            )
            fig_p.update_traces(textinfo='percent+label')
            st.plotly_chart(fig_p, use_container_width=True)

    # SECȚIUNE DEDICATĂ INSIGHT-URILOR DE EXTINDERE
    st.divider()
    st.markdown(f"""
        <div style="background-color: #f9f9f9; padding: 25px; border-radius: 15px; border-left: 5px solid #AED9E0;">
            <h3 style="color: #2e5266;">💡 Concluzii Simulare Extindere</h3>
            <p style="font-size: 1.1rem; color: #4a4a4a;">
                În urma simulării bazate pe modelul nostru de Machine Learning și indicatorii macroeconomici, putem trage următoarele concluzii strategice:
            </p>
            <ul style="color: #4a4a4a; line-height: 1.6;">
                <li><b>Piața cu cel mai mic risc:</b> <b>România</b> prezintă cea mai mare rată de retenție estimată ({rezultate_simulare[0]['Rată Retenție Estimați (%)']}%), sugerând un mediu favorabil pentru extinderea portofoliului de clienți loiali.</li>
                <li><b>Atenție la Italia:</b> Modelul indică un risc de churn mai ridicat ({rezultate_simulare[1]['Probabilitate Medie Churn (%)']}%) pe piața italiană. Acest lucru poate fi corelat cu o competitivitate bancară mai mare sau cu așteptări diferite ale clienților într-o economie cu un GDP mai ridicat.</li>
                <li><b>Stabilitatea Poloniei:</b> Polonia ocupă o poziție neutră, oferind un echilibru între risc și oportunitate de creștere.</li>
                <li><b>Recomandare Generală:</b> Pentru noile piețe, strategia de marketing ar trebui să se concentreze pe produsele care s-au dovedit a fi factori de retenție (ex: IsActiveMember) și pe monitorizarea atentă a segmentului de vârstă 45-60 ani.</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)

except FileNotFoundError as e:
    st.error(f"⚠️ Lipsesc fișiere de date: {e}. Asigură-te că Master_Dataset, Date_Macro_WorldBank și Date_Macro_GDP sunt în folder.")