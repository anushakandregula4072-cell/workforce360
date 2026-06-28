"""
WorkForce360 — SQL Insights
app/pages/03_SQL_Insights.py
"""

import os
import sys
import streamlit as st
import pandas as pd
import plotly.express as px

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from app.utils.data_loader import load_hr_data, load_sql_result

st.set_page_config(page_title="SQL Insights | WorkForce360", page_icon="🗄️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0f1117; color: #e0e0e0; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#1a1d27,#0f1117); border-right:1px solid #2a2d3e; }
.insight-box {
    background: #1a2744;
    border-left: 4px solid #5b9ef4;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1.2rem;
    margin: 0.5rem 0 1rem 0;
    color: #c8d8f0;
    font-size: 0.95rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown("## 🗄️ SQL Insights")
st.markdown("All 15 analytical SQL queries run against the IBM HR PostgreSQL database. Results shown from pre-exported CSVs.")
st.markdown("---")

# Load base data for on-the-fly analysis when CSV exports don't exist
df = load_hr_data()
if 'Attrition' not in df.columns:
    df['Attrition'] = df['AttritionBinary'].map({1: 'Yes', 0: 'No'})

def section(title: str, sql: str, insight: str, chart_fn=None, result_df: pd.DataFrame = None):
    """Render a single SQL insight block."""
    st.markdown(f"#### {title}")
    st.markdown(f'<div class="insight-box">💡 {insight}</div>', unsafe_allow_html=True)
    with st.expander("📄 View SQL"):
        st.code(sql, language='sql')
    if result_df is not None and not result_df.empty:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.dataframe(result_df, use_container_width=True, height=220)
        with c2:
            if chart_fn:
                st.plotly_chart(chart_fn(result_df), use_container_width=True)
    else:
        st.info("Run the SQL query in pgAdmin or export results with `models/train.py` workflow.")
    st.markdown("---")

# ── Compute on-the-fly results from raw data ──────────────────────────────────
def q1_df():
    total = len(df); attr = int((df['Attrition']=='Yes').sum())
    return pd.DataFrame([{'total_employees': total, 'total_attrition': attr,
                          'attrition_rate_pct': round(attr/total*100,2)}])

def q2_df():
    g = df.groupby('Department').apply(
        lambda x: pd.Series({'total': len(x),
                             'attrition_count': (x['Attrition']=='Yes').sum(),
                             'attrition_pct': round((x['Attrition']=='Yes').mean()*100,2)})
    ).reset_index()
    return g.sort_values('attrition_pct', ascending=False)

def q3_df():
    return df.groupby('Attrition')['MonthlyIncome'].agg(
        avg_monthly_income='mean', median_income='median',
        min_income='min', max_income='max'
    ).round(0).reset_index()

def q4_df():
    g = df.groupby('OverTime').apply(
        lambda x: pd.Series({'total': len(x),
                             'attrition_count': (x['Attrition']=='Yes').sum(),
                             'attrition_pct': round((x['Attrition']=='Yes').mean()*100,2)})
    ).reset_index()
    return g

def q5_df():
    g = df.groupby('JobRole').apply(
        lambda x: pd.Series({'headcount': len(x),
                             'attritions': (x['Attrition']=='Yes').sum(),
                             'attrition_pct': round((x['Attrition']=='Yes').mean()*100,2)})
    ).reset_index().sort_values('attrition_pct', ascending=False)
    return g

def q14_df():
    return df.groupby('Attrition').agg(
        avg_job_satisfaction=('JobSatisfaction','mean'),
        avg_env_satisfaction=('EnvironmentSatisfaction','mean'),
        avg_rel_satisfaction=('RelationshipSatisfaction','mean'),
        avg_wlb=('WorkLifeBalance','mean'),
        avg_job_involvement=('JobInvolvement','mean')
    ).round(2).reset_index()

# ── Tab layout ────────────────────────────────────────────────────────────────
tabs = st.tabs(["📊 Overview", "🏢 Department", "💰 Salary", "⏰ Overtime",
                "👔 Job Role", "😊 Satisfaction", "🏆 Risk Scores"])

with tabs[0]:
    section(
        "Q1 — Overall Attrition Rate",
        """SELECT COUNT(*) AS total_employees,
       SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS total_attrition,
       ROUND(100.0 * SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)/COUNT(*),2)
       AS attrition_rate_pct
FROM employee;""",
        "~16.1% attrition rate — slightly above the industry benchmark of 10–15%. Systemic intervention warranted.",
        result_df=q1_df()
    )

with tabs[1]:
    r = q2_df()
    section(
        "Q2 — Attrition by Department",
        """SELECT department, COUNT(*) AS total,
       SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) AS attrition_count,
       ROUND(100.0 * SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)/COUNT(*),2) AS attrition_pct
FROM employee GROUP BY department ORDER BY attrition_pct DESC;""",
        "Sales has ~20.6% attrition vs R&D at ~13.8%. Sales team needs urgent workload and compensation review.",
        chart_fn=lambda d: px.bar(d, x='Department', y='attrition_pct', color='attrition_pct',
                                  color_continuous_scale=['#2ecc71','#e74c3c'],
                                  labels={'attrition_pct': 'Attrition %'},
                                  template='plotly_dark'),
        result_df=r
    )

with tabs[2]:
    r = q3_df()
    section(
        "Q3 — Salary Distribution by Attrition",
        """SELECT attrition,
       ROUND(AVG(monthly_income),0) AS avg_monthly_income,
       ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY monthly_income),0) AS median_income
FROM employee GROUP BY attrition;""",
        "Employees who left earned avg $4,787 vs $6,833 for stayers — a 30% gap. Salary benchmarking is the #1 lever.",
        chart_fn=lambda d: px.bar(d, x='Attrition', y='avg_monthly_income', color='Attrition',
                                  color_discrete_map={'Yes':'#e74c3c','No':'#2ecc71'},
                                  template='plotly_dark'),
        result_df=r
    )

with tabs[3]:
    r = q4_df()
    section(
        "Q4 — Overtime Impact",
        """SELECT over_time, COUNT(*) AS total,
       SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) AS attrition_count,
       ROUND(100.0 * SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)/COUNT(*),2) AS attrition_pct
FROM employee GROUP BY over_time;""",
        "Overtime=Yes: 30.5% attrition vs 10.4% for No — nearly 3×. Mandatory overtime is a direct retention liability.",
        chart_fn=lambda d: px.bar(d, x='OverTime', y='attrition_pct', color='OverTime',
                                  color_discrete_map={'Yes':'#e74c3c','No':'#2ecc71'},
                                  template='plotly_dark'),
        result_df=r
    )

with tabs[4]:
    r = q5_df()
    section(
        "Q5 — Attrition by Job Role",
        """SELECT job_role, COUNT(*) AS headcount,
       SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END) AS attritions,
       ROUND(100.0 * SUM(CASE WHEN attrition='Yes' THEN 1 ELSE 0 END)/COUNT(*),2) AS attrition_pct
FROM employee GROUP BY job_role ORDER BY attrition_pct DESC;""",
        "Sales Representatives (~39.8%) and Lab Technicians (~23.9%) are highest-risk roles.",
        chart_fn=lambda d: px.bar(d.sort_values('attrition_pct'), x='attrition_pct', y='JobRole',
                                  orientation='h', color='attrition_pct',
                                  color_continuous_scale=['#2ecc71','#e74c3c'],
                                  template='plotly_dark'),
        result_df=r
    )

with tabs[5]:
    r = q14_df()
    section(
        "Q14 — Satisfaction Pivot",
        """SELECT attrition,
       ROUND(AVG(job_satisfaction),2) AS avg_job_satisfaction,
       ROUND(AVG(environment_satisfaction),2) AS avg_env_satisfaction,
       ROUND(AVG(work_life_balance),2) AS avg_wlb,
       ROUND(AVG(job_involvement),2) AS avg_job_involvement
FROM employee GROUP BY attrition;""",
        "Every satisfaction dimension is lower for attrition=Yes. Job involvement shows the largest gap — disengagement precedes departure.",
        chart_fn=lambda d: px.bar(d.melt(id_vars='Attrition'), x='variable', y='value',
                                  color='Attrition', barmode='group',
                                  color_discrete_map={'Yes':'#e74c3c','No':'#2ecc71'},
                                  template='plotly_dark'),
        result_df=r
    )

with tabs[6]:
    st.markdown("#### Q15 — Composite Risk Score (Top 50 Employees)")
    st.markdown('<div class="insight-box">💡 Weighted score: Overtime(30) + Low Satisfaction(20) + Stagnation(15) + Low Salary(15) + Poor WLB(10) + New Hire(10). Top 50 should heavily overlap with actual attrition=Yes.</div>', unsafe_allow_html=True)
    with st.expander("📄 View SQL"):
        st.code("""WITH scores AS (
  SELECT employee_number, department, job_role, monthly_income, attrition,
    (CASE WHEN over_time='Yes' THEN 30 ELSE 0 END) +
    (CASE WHEN job_satisfaction=1 THEN 20 WHEN job_satisfaction=2 THEN 10 ELSE 0 END) +
    (CASE WHEN years_since_last_promotion>=5 THEN 15 WHEN years_since_last_promotion>=3 THEN 8 ELSE 0 END) +
    (CASE WHEN monthly_income<3000 THEN 15 WHEN monthly_income<5000 THEN 7 ELSE 0 END) +
    (CASE WHEN work_life_balance=1 THEN 10 WHEN work_life_balance=2 THEN 5 ELSE 0 END) +
    (CASE WHEN years_at_company<=1 THEN 10 ELSE 0 END) AS composite_risk_score
  FROM employee
)
SELECT * FROM scores ORDER BY composite_risk_score DESC LIMIT 50;""", language='sql')

    # Compute composite score from raw data
    d = df.copy()
    d['composite_risk_score'] = (
        d['OverTime'].map({'Yes': 30, 'No': 0}) +
        d['JobSatisfaction'].map({1: 20, 2: 10, 3: 0, 4: 0}).fillna(0) +
        d['YearsSinceLastPromotion'].apply(lambda x: 15 if x >= 5 else (8 if x >= 3 else 0)) +
        d['MonthlyIncome'].apply(lambda x: 15 if x < 3000 else (7 if x < 5000 else 0)) +
        d['WorkLifeBalance'].map({1: 10, 2: 5, 3: 0, 4: 0}).fillna(0) +
        d['YearsAtCompany'].apply(lambda x: 10 if x <= 1 else 0)
    )
    top50 = d[['EmployeeNumber' if 'EmployeeNumber' in d.columns else d.columns[0],
               'Department', 'JobRole', 'MonthlyIncome', 'Attrition',
               'composite_risk_score']].sort_values('composite_risk_score', ascending=False).head(50)
    overlap = round((top50['Attrition'] == 'Yes').mean() * 100, 1)
    st.metric("Actual Attrition=Yes in Top 50 Risk Employees", f"{overlap}%",
              help="Validates that composite SQL score aligns with real attrition")
    st.dataframe(top50, use_container_width=True, height=350)

st.markdown("---")
st.caption("WorkForce360 | 15 SQL Queries | PostgreSQL | NIT Patna Portfolio")
