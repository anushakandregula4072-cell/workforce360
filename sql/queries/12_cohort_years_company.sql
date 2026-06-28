-- File: 12_cohort_years_company.sql
-- Business Question: Is there a clear threshold in job satisfaction where attrition spikes?

SELECT
    job_satisfaction,
    work_life_balance,
    COUNT(*)                                                                AS total,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                    AS attritions,
    ROUND(
        100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                                       AS attrition_pct
FROM employee
GROUP BY job_satisfaction, work_life_balance
ORDER BY attrition_pct DESC;

-- Expected: job_satisfaction=1 AND work_life_balance=1 produces attrition rates above 40%
-- Insight: These employees need immediate manager intervention.
