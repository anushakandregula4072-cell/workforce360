-- File: 15_composite_risk_score.sql
-- Business Question: Build a weighted composite attrition risk score for each employee.

WITH scores AS (
    SELECT
        employee_number,
        department,
        job_role,
        monthly_income,
        attrition,
        -- Weighted attrition signals
        (CASE WHEN over_time = 'Yes' THEN 30 ELSE 0 END)                              AS overtime_score,
        (CASE WHEN job_satisfaction = 1 THEN 20
              WHEN job_satisfaction = 2 THEN 10
              ELSE 0 END)                                                              AS satisfaction_score,
        (CASE WHEN years_since_last_promotion >= 5 THEN 15
              WHEN years_since_last_promotion >= 3 THEN 8
              ELSE 0 END)                                                              AS promotion_score,
        (CASE WHEN monthly_income < 3000 THEN 15
              WHEN monthly_income < 5000 THEN 7
              ELSE 0 END)                                                              AS salary_score,
        (CASE WHEN work_life_balance = 1 THEN 10
              WHEN work_life_balance = 2 THEN 5
              ELSE 0 END)                                                              AS wlb_score,
        (CASE WHEN years_at_company <= 1 THEN 10
              ELSE 0 END)                                                              AS tenure_score
    FROM employee
)
SELECT
    employee_number,
    department,
    job_role,
    monthly_income,
    attrition,
    (overtime_score + satisfaction_score + promotion_score
     + salary_score + wlb_score + tenure_score)                                       AS composite_risk_score
FROM scores
ORDER BY composite_risk_score DESC
LIMIT 50;

-- Insight: Top 50 by composite risk score should show high overlap with actual attrition=Yes.
-- Validates business logic as a standalone rule-based alternative to ML.
