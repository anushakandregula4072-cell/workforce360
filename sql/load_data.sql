-- File: load_data.sql
-- Purpose: Load IBM HR CSV into employee table via COPY
-- IMPORTANT: Replace the path below with the absolute path to your CSV file

COPY employee (
    age, attrition, business_travel, daily_rate, department,
    distance_from_home, education, education_field, employee_count,
    employee_number, environment_satisfaction, gender, hourly_rate,
    job_involvement, job_level, job_role, job_satisfaction, marital_status,
    monthly_income, monthly_rate, num_companies_worked, over18, over_time,
    percent_salary_hike, performance_rating, relationship_satisfaction,
    standard_hours, stock_option_level, total_working_years,
    training_times_last_year, work_life_balance, years_at_company,
    years_in_current_role, years_since_last_promotion, years_with_curr_manager
)
FROM 'C:/Users/Hemanth/Projects/WorkForce360/data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv'
DELIMITER ','
CSV HEADER;

-- Verify load
SELECT COUNT(*) AS total_rows FROM employee;
-- Expected: 1470
