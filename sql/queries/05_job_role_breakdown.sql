-- File: 05_job_role_breakdown.sql
-- Business Question: Which job roles are most at risk?

SELECT
    job_role,
    COUNT(*)                                                                AS headcount,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                    AS attritions,
    ROUND(
        100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                                       AS attrition_pct
FROM employee
GROUP BY job_role
ORDER BY attrition_pct DESC;

-- Expected: Sales Representatives ~39.8%, Lab Technicians ~23.9%
-- Insight: These two roles require tailored, high-priority retention programs.
