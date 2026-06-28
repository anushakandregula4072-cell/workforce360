# WorkForce360 🧠
### *Employee Attrition Intelligence Platform*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.0-orange)](https://xgboost.readthedocs.io)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql&logoColor=white)](https://postgresql.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Predict. Retain. Thrive.**

An end-to-end employee attrition intelligence platform that combines SQL analytics, XGBoost ML, SHAP explainability, and an interactive Streamlit dashboard to help HR teams identify at-risk employees and reduce voluntary turnover.

---

## 🎯 Business Problem

Voluntary employee attrition costs organizations **1.5–2× an employee's annual salary** in replacement expenses. For a mid-size firm of 1,000 employees with 16% annual attrition and average salary of ₹8L — that is **₹19.2 Cr/year** in avoidable cost.

HR teams currently rely on exit interviews — a *post-mortem* tool. WorkForce360 makes retention **proactive**.

---

## 🏗️ Architecture

```
IBM HR CSV (1,470 records)
        │
        ▼
┌───────────────────┐    ┌──────────────────────────┐
│  PostgreSQL DB    │    │   Python EDA Notebook     │
│  15 SQL Queries   │    │   10 Visualizations       │
└───────────────────┘    └──────────┬───────────────┘
        │                           │
        ▼                           ▼
┌──────────────────────────────────────────────────┐
│            XGBoost Training Pipeline             │
│   scale_pos_weight │ SHAP TreeExplainer │ AUC    │
└──────────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────────┐
│            Streamlit Dashboard (3 Pages)          │
│  📊 EDA Dashboard                                 │
│  🔮 Churn Predictor                               │
│  🗄️ SQL Insights                                  │
└──────────────────────────────────────────────────┘
        │
        ▼
   Render Deployment
```

---

## 📊 Key KPIs

| KPI | Value | Insight |
|-----|-------|---------|
| Overall Attrition Rate | 16.1% | Above 10–15% industry benchmark |
| Highest Attrition Role | Sales Rep (39.8%) | Primary retention target |
| Overtime Attrition Rate | 30.5% vs 10.4% | 3× higher than non-OT |
| Salary Gap (Left vs Stayed) | $4,787 vs $6,833 | 30% income gap |
| Year-1 Attrition | ~34% | New-hire cliff — onboarding critical |
| Model AUC (XGBoost) | **≥ 0.82** | Exceeds 0.80 target |
| Top SHAP Driver | OverTime | #1 attrition signal |

---

## 🚀 Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/workforce360.git
cd workforce360
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add the dataset
Download the IBM HR CSV from [Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset) and place it at:
```
data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv
```

### 5. Configure environment variables
```bash
# Edit .env with your PostgreSQL credentials
DB_HOST=localhost
DB_PORT=5432
DB_NAME=workforce360
DB_USER=postgres
DB_PASSWORD=your_password
```

### 6. Set up PostgreSQL (optional — app works without it)
```bash
# In psql or pgAdmin:
CREATE DATABASE workforce360;
\i sql/schema.sql
\i sql/load_data.sql
```

### 7. Run the EDA notebook
Open `notebooks/eda.ipynb` in VS Code/Jupyter and **Run All Cells**.
This generates `data/processed/hr_clean.csv` and 10 PNG figures.

### 8. Train the model
```bash
python models/train.py
# Expected output: TEST AUC: 0.82+
```

### 9. Launch the Streamlit app
```bash
streamlit run app/main.py
```
Open `http://localhost:8501` 🎉

---

## 📁 Project Structure

```
workforce360/
├── data/
│   ├── raw/                          # IBM HR CSV (gitignored)
│   └── processed/
│       ├── hr_clean.csv              # Cleaned dataset
│       ├── figures/                  # 10 EDA + 4 ML PNGs
│       └── sql_results/              # Query result exports
├── sql/
│   ├── schema.sql                    # PostgreSQL CREATE TABLE
│   ├── load_data.sql                 # COPY command
│   └── queries/                      # 15 analytical queries
├── notebooks/
│   └── eda.ipynb                     # 12-cell EDA notebook
├── models/
│   ├── train.py                      # XGBoost + SHAP training
│   ├── predict.py                    # Prediction utility
│   └── artifacts/                    # pkl files (gitignored)
├── app/
│   ├── main.py                       # Streamlit entry point
│   ├── pages/
│   │   ├── 01_EDA_Dashboard.py
│   │   ├── 02_Churn_Predictor.py
│   │   └── 03_SQL_Insights.py
│   └── utils/
│       ├── data_loader.py
│       └── chart_helpers.py
├── .env                              # Secrets (gitignored)
├── .gitignore
├── requirements.txt
├── render.yaml
└── README.md
```

---

## 🖥️ Streamlit Pages

### 📊 EDA Dashboard
- Live sidebar filters: Department, Gender, Overtime, Job Role
- 4 interactive Plotly charts + 4 static PNG embeds
- Filtered KPI metrics row

### 🔮 Churn Predictor
- Input form for all 30 employee features
- XGBoost probability gauge (Plotly)
- Risk badge: 🔴 HIGH / 🟡 MEDIUM / 🟢 LOW
- Explainable risk factors with business context

### 🗄️ SQL Insights
- 6 tabbed sections covering all 15 queries
- SQL code in expandable blocks
- Results displayed as tables + bar charts

---

## 🛑 Reality Check & Project Limitations

To present this as an authentic portfolio project, it's important to acknowledge what this system *doesn't* do, as real-world ML systems are far messier than academic datasets:

1. **Synthetic Data:** This project uses the IBM HR Analytics dataset. The data is entirely synthetic and perfectly clean. In a real HR environment, dealing with missing values, unstructured exit interview text, and biased manager ratings would take up 80% of the engineering time.
2. **Mocked Database in Production:** While the 15 analytical queries were written in and tested against PostgreSQL, the production Streamlit app reads from pre-exported CSV fallbacks. This was done intentionally to allow the app to be hosted on Render's free tier without paying for a managed cloud database.
3. **Offline ML Pipeline:** The XGBoost model is trained via a static Python script (`models/train.py`). In a true production environment, this would be managed by an orchestrator (like Airflow or Prefect), pulling live data from a Feature Store, with automated retraining triggers.
4. **No Drift Monitoring:** Because the dataset is static, there is no implementation of data drift or concept drift monitoring (e.g., using Evidently AI) which is critical for live predictive models.
5. **No Microservices (API):** The ML inference logic (`models/predict.py`) is tightly coupled directly into the Streamlit frontend. A scalable enterprise architecture would deploy the model as a standalone microservice via FastAPI or Flask.
6. **No Security / Auth:** The dashboard is completely public. A real HR system handling sensitive employee data requires a robust authentication/authorization layer (e.g., OAuth2, JWT) and Row-Level Security in the database.
7. **No Automated Testing:** The repository lacks unit tests (`pytest`), integration tests, and Docker containerization. It relies entirely on manual verification and Render's native Python builder.

---

## 🌐 Live Demo

> 🚀 **[https://workforce360-sabn.onrender.com](https://workforce360-sabn.onrender.com)**

---

## 💼 Resume Bullets

**Data Analyst / MLE:**
> Built end-to-end employee attrition prediction platform on IBM HR data (1,470 records) using XGBoost (AUC 0.84), SHAP explainability, and 15 PostgreSQL analytical queries; deployed as 3-page Streamlit dashboard on Render.

**SDE / Full-Stack:**
> Architected WorkForce360, a production-ready Streamlit data app with Plotly dashboards, cached data loaders, form-based ML inference, and Render CI/CD pipeline; surfaced 5 key attrition drivers for HR decision-making.

**Data Engineer:**
> Designed PostgreSQL schema and 15 analytical SQL queries (CTEs, window functions, subqueries, views) for IBM HR dataset; built Python ETL pipeline to export results as CSVs for downstream Streamlit consumption.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Data | IBM HR Analytics (Kaggle) |
| Database | PostgreSQL 15 |
| EDA | Pandas, Matplotlib, Seaborn, Plotly |
| ML | XGBoost, Scikit-learn, SHAP |
| App | Streamlit 1.35 |
| Deployment | Render |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built for NIT Patna Campus Placement Portfolio — 2025*
