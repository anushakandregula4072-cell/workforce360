-- File: 03_salary_analysis.sql
-- Business Question: Do employees who left earn significantly less?

SELECT
    attrition,
    ROUND(AVG(monthly_income), 0)                                              AS avg_monthly_income,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY monthly_income), 0)     AS median_income,
    MIN(monthly_income)                                                        AS min_income,
    MAX(monthly_income)                                                        AS max_income,
    ROUND(STDDEV(monthly_income), 0)                                           AS stddev_income
FROM employee
GROUP BY attrition;

-- Expected: Attrition=Yes avg ~$4,787 vs Attrition=No avg ~$6,833 (30% gap)
-- Insight: Salary benchmarking is the highest-leverage retention tool available.
