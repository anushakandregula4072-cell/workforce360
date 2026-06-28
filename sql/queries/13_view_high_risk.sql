-- File: 13_view_high_risk.sql
-- Business Question: Create a reusable view of employees flagged as high-risk for HR action.

CREATE OR REPLACE VIEW vw_high_risk_employees AS
SELECT
    employee_number,
    age,
    department,
    job_role,
    monthly_income,
    over_time,
    job_satisfaction,
    environment_satisfaction,
    work_life_balance,
    years_at_company,
    years_since_last_promotion,
    attrition
FROM employee
WHERE
    over_time = 'Yes'
    AND job_satisfaction <= 2
    AND years_since_last_promotion >= 3
ORDER BY monthly_income ASC;

-- Query the view
SELECT * FROM vw_high_risk_employees;
SELECT COUNT(*) AS high_risk_count FROM vw_high_risk_employees;

-- Insight: View returns employees matching all three risk criteria — a targeted HR action list.
