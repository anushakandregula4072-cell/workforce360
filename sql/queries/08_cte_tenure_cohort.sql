-- File: 08_cte_tenure_cohort.sql
-- Business Question: At what tenure point is attrition risk highest?

WITH tenure_cohorts AS (
    SELECT
        CASE
            WHEN years_at_company <= 1              THEN '0-1 Years'
            WHEN years_at_company BETWEEN 2 AND 4   THEN '2-4 Years'
            WHEN years_at_company BETWEEN 5 AND 9   THEN '5-9 Years'
            WHEN years_at_company BETWEEN 10 AND 19 THEN '10-19 Years'
            ELSE '20+ Years'
        END AS tenure_band,
        attrition
    FROM employee
),
cohort_stats AS (
    SELECT
        tenure_band,
        COUNT(*)                                                            AS total,
        SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                AS attritions
    FROM tenure_cohorts
    GROUP BY tenure_band
)
SELECT
    tenure_band,
    total,
    attritions,
    ROUND(100.0 * attritions / total, 2)                                   AS attrition_pct
FROM cohort_stats
ORDER BY attrition_pct DESC;

-- Expected: 0-1 Years ~34% attrition — the "new hire cliff"
-- Insight: Onboarding quality is critical for the first 12 months.
