-- File: 02_attrition_by_dept.sql
-- Business Question: Which department has the highest attrition burden?

SELECT
    department,
    COUNT(*)                                                                AS total,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                    AS attrition_count,
    ROUND(
        100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                                       AS attrition_pct
FROM employee
GROUP BY department
ORDER BY attrition_pct DESC;

-- Expected: Sales ~20.6%, HR ~19.0%, R&D ~13.8%
-- Insight: Sales team needs urgent intervention on workload and compensation.
