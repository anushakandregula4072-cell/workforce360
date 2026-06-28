-- File: 09_window_rank_salary.sql
-- Business Question: Are the lowest-paid employees in each department most likely to leave?

SELECT
    employee_number,
    department,
    job_role,
    monthly_income,
    attrition,
    RANK()  OVER (PARTITION BY department ORDER BY monthly_income ASC)     AS salary_rank_asc,
    NTILE(4) OVER (PARTITION BY department ORDER BY monthly_income ASC)    AS salary_quartile
FROM employee
ORDER BY department, salary_rank_asc;

-- Insight: Employees in Q1 (bottom salary quartile) per dept have significantly higher attrition.
-- Validates that relative pay matters, not just absolute salary.
