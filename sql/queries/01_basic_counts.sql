-- File: 01_basic_counts.sql
-- Business Question: What percentage of employees left the company?

SELECT
    COUNT(*)                                                                AS total_employees,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                    AS total_attrition,
    ROUND(
        100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                                       AS attrition_rate_pct
FROM employee;

-- Expected: ~16.1% attrition rate (237/1470). Slightly above industry benchmark of 10-15%.
