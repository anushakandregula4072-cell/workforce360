-- File: 14_satisfaction_pivot.sql
-- Business Question: How do different satisfaction dimensions compare for stayed vs left employees?

SELECT
    attrition,
    ROUND(AVG(job_satisfaction), 2)           AS avg_job_satisfaction,
    ROUND(AVG(environment_satisfaction), 2)   AS avg_env_satisfaction,
    ROUND(AVG(relationship_satisfaction), 2)  AS avg_rel_satisfaction,
    ROUND(AVG(work_life_balance), 2)          AS avg_wlb,
    ROUND(AVG(job_involvement), 2)            AS avg_job_involvement
FROM employee
GROUP BY attrition;

-- Expected: Every satisfaction dimension is lower for attrition=Yes employees.
-- Insight: Job involvement shows the largest gap — disengagement precedes departure.
