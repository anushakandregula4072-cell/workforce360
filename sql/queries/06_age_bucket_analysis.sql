-- File: 06_age_bucket_analysis.sql
-- Business Question: Which age groups have the highest attrition?

SELECT
    CASE
        WHEN age < 25            THEN 'Under 25'
        WHEN age BETWEEN 25 AND 34 THEN '25-34'
        WHEN age BETWEEN 35 AND 44 THEN '35-44'
        WHEN age BETWEEN 45 AND 54 THEN '45-54'
        ELSE '55+'
    END                                                                     AS age_group,
    COUNT(*)                                                                AS total,
    SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                    AS attritions,
    ROUND(
        100.0 * SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2
    )                                                                       AS attrition_pct
FROM employee
GROUP BY age_group
ORDER BY attrition_pct DESC;

-- Expected: Under-25 ~37.5%, 55+ lowest
-- Insight: Early-career employees need mentorship and clear growth paths.
