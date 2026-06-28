"""
WorkForce360 — EDA Dashboard
app/pages/01_EDA_Dashboard.py
"""

import os
import streamlit as st
import pandas as pd
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from app.utils.data_loader import load_hr_data, figure_path, figure_exists
from app.utils.chart_helpers import (
    attrition_bar, salary_histogram, overtime_bar, age_group_chart
)

st.set_page_config(page_title="EDA Dashboard | WorkForce360", page_icon="📊", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0f1117; color: #e0e0e0; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#1a1d27,#0f1117); border-right:1px solid #2a2d3e; }
[data-testid="metric-container"] { background:#1e2235; border:1px solid #2e3455; border-radius:10px; padding:1rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("## 📊 EDA Dashboard")
st.markdown("Interactive exploration of the IBM HR dataset with live sidebar filters.")
st.markdown("---")

# ── Load Data ─────────────────────────────────────────────────────────────────
df = load_hr_data()

# Ensure Attrition column exists for chart helpers that need it
if 'Attrition' not in df.columns:
    df['Attrition'] = df['AttritionBinary'].map({1: 'Yes', 0: 'No'})

# ── Sidebar Filters (multiselect with default=all) ────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Filters")

    all_depts = sorted(df['Department'].unique().tolist())
    dept_sel  = st.multiselect("Department", all_depts, default=all_depts)

    all_genders = sorted(df['Gender'].unique().tolist())
    gender_sel  = st.multiselect("Gender", all_genders, default=all_genders)

    all_ot = sorted(df['OverTime'].unique().tolist())
    ot_sel = st.multiselect("Overtime", all_ot, default=all_ot)

    all_roles = sorted(df['JobRole'].unique().tolist())
    role_sel  = st.multiselect("Job Role", all_roles, default=all_roles)

# Apply filters
mask = (
    df['Department'].isin(dept_sel) &
    df['Gender'].isin(gender_sel) &
    df['OverTime'].isin(ot_sel) &
    df['JobRole'].isin(role_sel)
)
filtered = df[mask]

if filtered.empty:
    st.warning("No data matches the selected filters. Please adjust.")
    st.stop()

# ── Filtered KPI Row ──────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
attr_col = 'AttritionBinary' if 'AttritionBinary' in filtered.columns else None
attr_n   = int(filtered['AttritionBinary'].sum()) if attr_col else int((filtered['Attrition']=='Yes').sum())
attr_r   = round(attr_n / len(filtered) * 100, 1)

col1.metric("👥 Filtered Employees",    f"{len(filtered):,}")
col2.metric("📉 Attrition Rate",        f"{attr_r}%")
col3.metric("💰 Avg Monthly Income",    f"${int(filtered['MonthlyIncome'].mean()):,}")
col4.metric("⏱️ Avg Overtime Workers",
            f"{int((filtered['OverTime']=='Yes').sum()):,}")

st.markdown("---")

# ── Charts Row 1 ─────────────────────────────────────────────────────────────
c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        attrition_bar(filtered, 'Department', 'Attrition Rate by Department'),
        use_container_width=True
    )
with c2:
    st.plotly_chart(
        attrition_bar(filtered, 'JobRole', 'Attrition Rate by Job Role'),
        use_container_width=True
    )

# ── Charts Row 2 ─────────────────────────────────────────────────────────────
c3, c4 = st.columns(2)
with c3:
    st.plotly_chart(salary_histogram(filtered), use_container_width=True)
with c4:
    st.plotly_chart(overtime_bar(filtered), use_container_width=True)

# ── Charts Row 3 ─────────────────────────────────────────────────────────────
st.plotly_chart(age_group_chart(filtered), use_container_width=True)

st.markdown("---")
st.markdown("### 🗂️ Static EDA Figures (from notebook)")

# Embedded PNGs from EDA notebook
fig_map = {
    "Correlation Heatmap":       "07_correlation_heatmap.png",
    "Tenure vs Attrition":       "09_tenure_attrition.png",
    "Satisfaction Breakdown":    "08_satisfaction_breakdown.png",
    "Business Travel":           "10_travel_attrition.png",
}

cols = st.columns(2)
for i, (label, fname) in enumerate(fig_map.items()):
    path = figure_path(fname)
    with cols[i % 2]:
        if figure_exists(fname):
            st.image(path, caption=label, use_container_width=True)
        else:
            st.info(f"📌 **{label}** — Run `notebooks/eda.ipynb` to generate this chart.")

st.markdown("---")
st.caption("WorkForce360 | IBM HR Analytics | NIT Patna Portfolio Project")
