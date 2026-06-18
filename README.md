# 🏦 Banking Analytics & Expansion Dashboard
### *Integrated Micro-Behavioral Analysis and Strategic Expansion based on Macroeconomic Indicators*

---

## 🌍 About the Project

This project is an interactive **Business Intelligence and Machine Learning** application built in Python using the **Streamlit** framework. The main objective of the application is to analyze customer behavior in a European banking portfolio and evaluate the risks associated with the bank's expansion strategy into new markets (Romania, Italy, and Poland).

Unlike traditional customer churn analyses, this dashboard integrates two analytical dimensions:
1. **Micro-Level (Individual)**: Demographics and financial details specific to each customer (credit score, age, tenure, balance, number of products, estimated salary, card ownership, and active member status).
2. **Macro-Level (Economic)**: Official macroeconomic indicators from the **World Bank** and GDP data (GDP per Capita) to understand how the national economic context influences customer loyalty and churn rates.

---

## 🛠️ Technology Stack

The application is built using a modern Data Science and Web Application stack:
* **Core Logic & Web UI**: [Streamlit](https://streamlit.io/) (for the interactive web interface)
* **Data Manipulation**: [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/)
* **Interactive Visualizations**: [Plotly Express](https://plotly.com/python/plotly-express/) & [Plotly Graph Objects](https://plotly.com/python/graph-objects/)
* **Machine Learning**: [Scikit-Learn](https://scikit-learn.org/) (StandardScaler for feature scaling, LogisticRegression for classification, train-test splitting, and evaluation metrics)
* **Statistical Modeling**: [Statsmodels](https://www.statsmodels.org/)

---

## 📂 Project Structure

The project is organized according to the standard architecture for multi-page Streamlit applications:

```text
📁 Proiect Pachete/
│
├── 📄 Home.py                    # Main application page (Global KPIs & dataset overview)
│
├── 📁 pages/                     # Secondary pages/modules of the dashboard
│   ├── 📄 1_Context_Macro.py     # Macroeconomic context and regional correlation module
│   ├── 📄 2_Analiza_Clienti.py   # Micro-segmentation and customer behavior analysis module
│   └── 📄 3_Predictie_Extindere.py# Machine Learning modeling, What-If simulation & expansion analysis
│
├── 📁 Data/                      # Dataset files used by the application
│   ├── 📄 Master_Dataset.csv     # Consolidated dataset (micro + macro) with 10,000 customers
│   ├── 📄 Date_Macro_GDP.csv     # GDP per Capita data per country
│   └── 📄 Date_Macro_WorldBank.csv# World Bank macro indicators (agricultural employment, arable land)
│
├── 📄 requirements.txt           # Python package dependencies required to run the project
└── 📄 README.md                  # Project documentation (this file)
```

---

## 📊 Application Modules

### 1. 🏠 Main Page (`Home.py`)
* Loads the consolidated dataset `Master_Dataset.csv`.
* Calculates and displays global high-level KPIs: **Total Customers**, **Active Countries**, **Global Churn Rate**, and **Average Account Balance**.
* Displays an interactive sample of the master dataset.

### 2. 🌍 Macro Context (`1_Context_Macro.py`)
* **Dynamic Segmentation**: Filters customers by country (France, Germany, Spain), gender, and age range directly from the sidebar.
* **Micro-Behavioral Correlation**: Visualizes portfolio distribution with interactive Donut Charts and age vs. churn distributions using Histograms.
* **Economic Impact**: Maps World Bank indicators (e.g., employment in agriculture) against country churn rates using scatter plots and examines natural resource structure (Arable land % vs. value added).
* **Business Insights**: Translates macro indicators into actionable business advice, such as proposing flexible credit solutions for agricultural regions with seasonal income volatility.

### 3. 👥 Customer Analysis (`2_Analiza_Clienti.py`)
* **Prosperity vs. Loyalty**: A *Bubble Chart* correlating country GDP per capita with customer churn rates.
* **Capital Concentration Sunburst**: A hierarchical tree showing total balance breakdown across countries, genders, and active status.
* **Correlation Heatmap**: An interactive correlation matrix calculating statistical relationships among all numerical variables.
* **Detailed Age Analysis**: Explores age as the most critical risk factor with Bar Charts showing churn probability per age bracket, combined with Violin Plots to view gaussian distribution.

### 4. 🚀 Prediction & Expansion (`3_Predictie_Extindere.py`)
* **ML Model Performance**: Trains a binary classification **Logistic Regression** model (using balanced class weights and standardized scaling). Displays model accuracy (around 70-80% on test split) and detailed metrics (Precision, Recall, F1-Score).
* **What-If Predictor (Individual Form)**: Interactive UI where users can input credit score, age, tenure, balance, estimated salary, and products to predict individual churn probability in real time.
* **Expansion Risk Simulation**: Uses macroeconomic indicators to generate synthetic profiles and simulate customer behavior in potential new markets: **Romania**, **Italy**, and **Poland**. Computes average retention vs. churn predictions, visualized with interactive Pie Charts.

---

## 💾 Datasets and Variables

### `Master_Dataset.csv`
This dataset contains **10,000 customer records** enriched with country-level macro statistics. Key features include:
* `CreditScore`: Credit score rating of the client (300 - 850)
* `Geography`: Customer's country of residence (France, Germany, Spain)
* `Gender`: Customer's gender (Male, Female)
* `Age`: Age of the customer
* `Tenure`: Number of years active with the bank
* `Balance`: Current account balance
* `NumOfProducts`: Number of banking products used (1 to 4)
* `HasCrCard`: Credit card ownership indicator (1 = Yes, 0 = No)
* `IsActiveMember`: Active membership status (1 = Yes, 0 = No)
* `EstimatedSalary`: Annual estimated salary of the customer
* `Exited`: Churn status flag (`Client Activ` or `Client Pierdut (Churn)`)
* `GDP_2017`: GDP per Capita (2017) mapped to the customer's country
* `Angajati_Agricultura`: Employment in agriculture (% of total employment)

---

## ⚙️ Installation and Setup

Follow these steps to set up and run the application locally on your machine:

### 1. Navigate to the project root directory
Open your terminal and change directory to the project folder:
```bash
cd "d:\facultate\An 3\Sem 2\Proiecte\Proiect Pachete"
```

### 2. Create and activate a Virtual Environment (Venv)
We recommend isolating project dependencies in a virtual environment:

* **On Windows (PowerShell / Command Prompt)**:
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  ```

### 3. Install required packages
Install all dependencies listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit application
Launch the web interface using the main entry-point script:
```bash
streamlit run Home.py
```

The application will start running and should automatically open in your default browser at:
👉 **`http://localhost:8501`**

---

## 📈 Key Analytical Insights
* **The Age Inflexion Point**: Churn rates increase exponentially after age 40, peaking significantly in the **50-60 age range**. Because older customers hold higher average balances, losing them represents a disproportionate liquidity risk.
* **Macro Stability and Seasonality**: Markets with higher shares of agricultural employment (e.g., Romania, Poland) tend to experience seasonal fluctuations in deposit balances, highlighting opportunities for seasonal credit lines.
* **Expansion Projections**: Logistic Regression simulation indicates that **Romania** holds the lowest relative risk (highest predicted average retention rate), while **Italy** shows higher churn risks, likely driven by high local market competitiveness and distinct customer expectations in higher GDP environments.

---
*Developed for the academic project under the Faculty of Cybernetics, Statistics and Economic Informatics.*
