"""
WorkForce360 — Streamlit Entry Point
app/main.py

Run: streamlit run app/main.py
"""

import os
import sys

# Ensure project root is on path so 'app.utils' resolves correctly
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
from app.utils.data_loader import load_hr_data

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="WorkForce360 | Attrition Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS — dark mode + gradient header ──────────────────────────────────
st.markdown("""
<style>
/* ─── Font ─────────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ─── Background ────────────────────────────────────────────────────────── */
.stApp { background: #0f1117; color: #e0e0e0; }

/* ─── Sidebar ───────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1d27 0%, #0f1117 100%);
    border-right: 1px solid #2a2d3e;
}

/* ─── Gradient header card ──────────────────────────────────────────────── */
.hero-header {
    background: linear-gradient(135deg, #1a1d27 0%, #232740 50%, #1a2744 100%);
    border: 1px solid #2a3550;
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(90deg, #5b9ef4, #a78bfa, #f472b6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.hero-tagline {
    font-size: 1.05rem;
    color: #8b9dc3;
    margin-top: 0.4rem;
    font-style: italic;
}

/* ─── KPI metric cards ──────────────────────────────────────────────────── */
.kpi-card {
    background: linear-gradient(135deg, #1e2235, #252a40);
    border: 1px solid #2e3455;
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
}
.kpi-value { font-size: 2rem; font-weight: 700; color: #5b9ef4; }
.kpi-label { font-size: 0.85rem; color: #8b9dc3; margin-top: 0.3rem; }

/* ─── Section dividers ──────────────────────────────────────────────────── */
hr { border-color: #2a2d3e; }

/* ─── Streamlit metric widget ───────────────────────────────────────────── */
[data-testid="metric-container"] {
    background: #1e2235;
    border: 1px solid #2e3455;
    border-radius: 10px;
    padding: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ── Hero Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <p class="hero-title">🧠 WorkForce360</p>
    <p class="hero-tagline">Employee Attrition Intelligence Platform &nbsp;|&nbsp; <em>Predict. Retain. Thrive.</em></p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 WorkForce360")
    st.markdown("---")
    st.markdown("""
**Navigate:**
- 📊 EDA Dashboard
- 🔮 Churn Predictor
- 🗄️ SQL Insights
""")
    st.markdown("---")
    st.markdown("""
**Dataset:** IBM HR Analytics  
**Records:** 1,470 employees  
**Model:** XGBoost + SHAP  
**Target AUC:** ≥ 0.80
""")
    st.markdown("---")
    st.caption("Built for NIT Patna Portfolio | 2025")

# ── Load Data ─────────────────────────────────────────────────────────────────
df = load_hr_data()

# ── KPI Summary Row ───────────────────────────────────────────────────────────
total       = len(df)
attrition_n = int(df['AttritionBinary'].sum()) if 'AttritionBinary' in df.columns \
              else int((df['Attrition'] == 'Yes').sum())
attr_rate   = round(attrition_n / total * 100, 1)
avg_salary  = int(df['MonthlyIncome'].mean())
avg_tenure  = round(df['YearsAtCompany'].mean(), 1)

col1, col2, col3, col4 = st.columns(4)
col1.metric("👥 Total Employees",    f"{total:,}")
col2.metric("📉 Attrition Rate",     f"{attr_rate}%",   delta=f"{attr_rate - 16.1:+.1f}% vs 16.1% avg")
col3.metric("💰 Avg Monthly Income", f"${avg_salary:,}")
col4.metric("🗓️ Avg Tenure",         f"{avg_tenure} yrs")

st.markdown("---")

# ── Quick Insights ────────────────────────────────────────────────────────────
st.markdown("### 📌 Key Findings at a Glance")
c1, c2, c3 = st.columns(3)
with c1:
    st.info("**Overtime** employees churn at **30.5%** — nearly 3× the baseline rate.")
with c2:
    st.warning("**Sales Reps** have **39.8%** attrition — the highest-risk job role.")
with c3:
    st.error("**Year 1** employees show **~34%** attrition — the new-hire cliff.")

st.markdown("---")
st.markdown("### 🗺️ Platform Overview")
st.markdown("""
| Page | What you'll find |
|------|-----------------|
| 📊 **EDA Dashboard** | Interactive filters, 6 Plotly charts, salary & satisfaction breakdowns |
| 🔮 **Churn Predictor** | Enter any employee's attributes → get instant attrition risk score |
| 🗄️ **SQL Insights** | All 15 analytical SQL queries with results, charts & business insights |
""")
