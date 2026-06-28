-- File: 10_window_running_attrition.sql
-- Business Question: How has attrition accumulated across years at company?

WITH yearly AS (
    SELECT
        years_at_company,
        COUNT(*)                                                            AS total,
        SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END)                AS attritions
    FROM employee
    GROUP BY years_at_company
)
SELECT
    years_at_company,
    total,
    attritions,
    SUM(attritions) OVER (ORDER BY years_at_company)                       AS running_attrition_total,
    ROUND(
        100.0 * SUM(attritions) OVER (ORDER BY years_at_company)
        / SUM(attritions) OVER (), 2
    )                                                                       AS cumulative_pct_of_total_attrition
FROM yearly
ORDER BY years_at_company;

-- Expected: ~50% of all attrition happens within the first 3 years
-- Insight: Strongest argument for investing in early-career retention programs.
