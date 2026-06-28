-- File: 11_subquery_above_avg_income.sql
-- Business Question: How many employees are paid below their department's average income?

SELECT
    e.employee_number,
    e.department,
    e.job_role,
    e.monthly_income,
    e.attrition,
    dept_avg.avg_dept_income,
    ROUND(e.monthly_income - dept_avg.avg_dept_income, 0)                  AS income_vs_dept_avg
FROM employee e
JOIN (
    SELECT
        department,
        ROUND(AVG(monthly_income), 0)                                      AS avg_dept_income
    FROM employee
    GROUP BY department
) AS dept_avg ON e.department = dept_avg.department
WHERE e.monthly_income < dept_avg.avg_dept_income
ORDER BY income_vs_dept_avg ASC;

-- Insight: Employees earning furthest below dept average are disproportionately in attrition=Yes group.
