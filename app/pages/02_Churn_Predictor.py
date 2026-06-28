"""
WorkForce360 — Churn Predictor
app/pages/02_Churn_Predictor.py
"""

import os
import sys
import streamlit as st
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from app.utils.chart_helpers import risk_gauge

st.set_page_config(page_title="Churn Predictor | WorkForce360", page_icon="🔮", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: #0f1117; color: #e0e0e0; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#1a1d27,#0f1117); border-right:1px solid #2a2d3e; }
.risk-badge {
    display: inline-block;
    padding: 0.5rem 1.5rem;
    border-radius: 30px;
    font-size: 1.3rem;
    font-weight: 700;
    margin: 0.5rem 0;
}
.factor-card {
    background: #1e2235;
    border: 1px solid #2e3455;
    border-radius: 10px;
    padding: 0.8rem 1.2rem;
    margin: 0.4rem 0;
}
</style>
""", unsafe_allow_html=True)

st.markdown("## 🔮 Churn Predictor")
st.markdown("Enter an employee's profile below to get their predicted attrition risk score.")
st.markdown("---")

# ── Graceful fallback if model artifacts not yet generated ────────────────────
try:
    from models.predict import predict_attrition, artifacts_exist
    _model_ready = artifacts_exist()
except Exception:
    _model_ready = False

if not _model_ready:
    st.warning("""
⚠️ **Model artifacts not found.**

To enable predictions, run the training script first:
```bash
python models/train.py
```
This generates `xgb_model.pkl`, `label_encoders.pkl`, and `feature_columns.pkl`
inside `models/artifacts/`.
""")

# ── Input Form ────────────────────────────────────────────────────────────────
st.markdown("### 📝 Employee Profile")

with st.form("predictor_form"):
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("**Demographics**")
        age             = st.slider("Age",               18, 60, 30)
        gender          = st.selectbox("Gender",         ["Male", "Female"])
        marital_status  = st.selectbox("Marital Status", ["Single", "Married", "Divorced"])
        education       = st.selectbox("Education Level (1=Below College … 5=Doctor)",
                                       [1, 2, 3, 4, 5], index=2)
        education_field = st.selectbox("Education Field",
                                       ["Life Sciences", "Medical", "Marketing",
                                        "Technical Degree", "Human Resources", "Other"])

    with c2:
        st.markdown("**Job Details**")
        department       = st.selectbox("Department",
                                        ["Research & Development", "Sales", "Human Resources"])
        job_role         = st.selectbox("Job Role",
                                        ["Sales Executive", "Research Scientist",
                                         "Laboratory Technician", "Manufacturing Director",
                                         "Healthcare Representative", "Manager",
                                         "Sales Representative", "Research Director",
                                         "Human Resources"])
        job_level        = st.selectbox("Job Level (1–5)", [1, 2, 3, 4, 5])
        business_travel  = st.selectbox("Business Travel",
                                        ["Non-Travel", "Travel_Rarely", "Travel_Frequently"])
        over_time        = st.selectbox("Overtime", ["No", "Yes"])
        monthly_income   = st.number_input("Monthly Income ($)", 1000, 20000, 5000, step=500)
        percent_hike     = st.slider("Salary Hike % Last Year", 0, 25, 12)

    with c3:
        st.markdown("**Satisfaction & Tenure**")
        job_satisfaction        = st.selectbox("Job Satisfaction (1–4)",      [1, 2, 3, 4], index=2)
        env_satisfaction        = st.selectbox("Environment Satisfaction (1–4)", [1, 2, 3, 4], index=2)
        rel_satisfaction        = st.selectbox("Relationship Satisfaction (1–4)", [1, 2, 3, 4], index=2)
        work_life_balance       = st.selectbox("Work-Life Balance (1–4)",     [1, 2, 3, 4], index=2)
        job_involvement         = st.selectbox("Job Involvement (1–4)",       [1, 2, 3, 4], index=2)
        years_at_company        = st.slider("Years at Company",         0, 40, 5)
        years_in_role           = st.slider("Years in Current Role",    0, 20, 3)
        years_since_promotion   = st.slider("Years Since Last Promotion", 0, 15, 1)
        years_with_manager      = st.slider("Years with Current Manager", 0, 17, 3)
        num_companies           = st.slider("Num Companies Worked",     0, 10, 2)
        training_times          = st.slider("Training Times Last Year", 0, 6,  2)
        total_working_years     = st.slider("Total Working Years",      0, 40, 8)
        distance_from_home      = st.slider("Distance from Home (km)",  1, 29, 8)
        stock_option_level      = st.selectbox("Stock Option Level", [0, 1, 2, 3])

    submitted = st.form_submit_button("🔮 Predict Attrition Risk", use_container_width=True)

# ── Prediction Results ────────────────────────────────────────────────────────
if submitted:
    input_dict = {
        'Age':                       age,
        'BusinessTravel':            business_travel,
        'DailyRate':                 500,
        'Department':                department,
        'DistanceFromHome':          distance_from_home,
        'Education':                 education,
        'EducationField':            education_field,
        'EnvironmentSatisfaction':   env_satisfaction,
        'Gender':                    gender,
        'HourlyRate':                60,
        'JobInvolvement':            job_involvement,
        'JobLevel':                  job_level,
        'JobRole':                   job_role,
        'JobSatisfaction':           job_satisfaction,
        'MaritalStatus':             marital_status,
        'MonthlyIncome':             monthly_income,
        'MonthlyRate':               14000,
        'NumCompaniesWorked':        num_companies,
        'OverTime':                  over_time,
        'PercentSalaryHike':         percent_hike,
        'PerformanceRating':         3,
        'RelationshipSatisfaction':  rel_satisfaction,
        'StockOptionLevel':          stock_option_level,
        'TotalWorkingYears':         total_working_years,
        'TrainingTimesLastYear':     training_times,
        'WorkLifeBalance':           work_life_balance,
        'YearsAtCompany':            years_at_company,
        'YearsInCurrentRole':        years_in_role,
        'YearsSinceLastPromotion':   years_since_promotion,
        'YearsWithCurrManager':      years_with_manager,
    }

    if not _model_ready:
        st.error("⚠️ Cannot predict — model artifacts missing. Run `python models/train.py` first.")
    else:
        with st.spinner("Calculating risk score..."):
            result = predict_attrition(input_dict)

        st.markdown("---")
        st.markdown("### 🎯 Risk Assessment")

        g1, g2 = st.columns([1, 1])
        with g1:
            st.plotly_chart(risk_gauge(result['probability']), use_container_width=True)

        with g2:
            st.markdown(f"""
<div style="text-align:center; padding:1.5rem;">
    <div class="risk-badge" style="background:{result['risk_color']}22;
         border:2px solid {result['risk_color']}; color:{result['risk_color']};">
        {result['risk_emoji']} {result['risk_label']}
    </div>
    <h2 style="color:{result['risk_color']}; margin-top:1rem;">
        {result['probability']*100:.1f}% Attrition Probability
    </h2>
    <p style="color:#8b9dc3;">Company baseline: <strong>16.1%</strong></p>
</div>
""", unsafe_allow_html=True)

        # Key risk factors from form inputs
        st.markdown("---")
        st.markdown("### 🔑 Key Risk Factors Detected")
        factors = []
        if over_time == "Yes":
            factors.append(("🔴 Overtime = Yes", "Overtime employees churn at ~30.5% — 3× the baseline."))
        if job_satisfaction <= 2:
            factors.append(("🟡 Low Job Satisfaction", f"Satisfaction score {job_satisfaction}/4 is below the retention threshold."))
        if years_since_promotion >= 3:
            factors.append(("🟡 No Recent Promotion", f"{years_since_promotion} years since last promotion — stagnation signal."))
        if monthly_income < 3500:
            factors.append(("🔴 Low Monthly Income", f"${monthly_income:,} is below the at-risk income threshold of $3,500."))
        if business_travel == "Travel_Frequently":
            factors.append(("🟡 Frequent Traveler", "Frequent travelers show 24.9% attrition vs 8% for non-travelers."))
        if years_at_company <= 1:
            factors.append(("🔴 New Hire", "Year-1 employees show ~34% attrition — the new-hire cliff."))
        if work_life_balance == 1:
            factors.append(("🔴 Poor Work-Life Balance", "WLB score of 1/4 is the lowest retention group."))

        if factors:
            for title, detail in factors:
                st.markdown(f"""
<div class="factor-card">
    <strong>{title}</strong><br/>
    <span style="color:#8b9dc3; font-size:0.9rem;">{detail}</span>
</div>
""", unsafe_allow_html=True)
        else:
            st.success("✅ No major individual risk factors detected. Overall risk appears low.")

st.markdown("---")
st.caption("WorkForce360 | Predictions powered by XGBoost + SHAP | NIT Patna Portfolio")
