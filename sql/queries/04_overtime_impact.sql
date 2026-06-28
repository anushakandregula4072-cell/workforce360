-- File: 04_overtime_impact.sql
-- Business Question: Is working overtime correlated with higher attrition?

SELECT
    over_time,
    COUNT(*)                                                                AS total,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                    AS attrition_count,
    ROUND(
        100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                                       AS attrition_pct
FROM employee
GROUP BY over_time;

-- Expected: Overtime=Yes ~30.5% vs Overtime=No ~10.4% — nearly 3x higher
-- Insight: Mandatory overtime policies are a direct retention liability.
