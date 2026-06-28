-- File: 07_case_when_risk_flag.sql
-- Business Question: How many employees have multiple high-risk attributes simultaneously?

SELECT
    employee_number,
    age,
    department,
    job_role,
    monthly_income,
    over_time,
    job_satisfaction,
    attrition,
    CASE
        WHEN over_time = 'Yes'
             AND job_satisfaction <= 2
             AND monthly_income < 3000              THEN 'HIGH RISK'
        WHEN over_time = 'Yes'
             AND (job_satisfaction <= 2
                  OR monthly_income < 3000)         THEN 'MEDIUM RISK'
        WHEN job_satisfaction = 1
             OR environment_satisfaction = 1        THEN 'WATCH'
        ELSE 'LOW RISK'
    END                                             AS risk_flag
FROM employee
ORDER BY risk_flag, monthly_income;

-- Insight: HIGH RISK group expected to overlap strongly with actual attrition=Yes.
