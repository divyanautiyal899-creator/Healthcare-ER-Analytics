CREATE DATABASE healthcare_db;
USE healthcare_db;

CREATE TABLE er_patients (
    patient_id      VARCHAR(20) PRIMARY KEY,
    admission_date  DATETIME,
    first_initial   CHAR(1),
    last_name       VARCHAR(50),
    gender          VARCHAR(20),
    age             INT,
    race            VARCHAR(60),
    department      VARCHAR(60),
    admitted        TINYINT,
    satisfaction    INT NULL,
    wait_time       INT
);

-- Import using Table Data Import Wizard in MySQL Workbench
-- or the command below (file path may change)
LOAD DATA LOCAL INFILE 'data/er_for_sql.csv'
INTO TABLE er_patients
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(patient_id, admission_date, first_initial, last_name, gender, age,
 race, department, admitted, @sat, wait_time)
SET satisfaction = NULLIF(@sat, '');

-- Q1. Total number of patients
SELECT COUNT(*) AS total_patients FROM er_patients;

-- Q2. Gender-wise patient count
SELECT gender, COUNT(*) AS patients
FROM er_patients
GROUP BY gender;

-- Q3. Average, minimum and maximum waiting time
SELECT ROUND(AVG(wait_time),2) AS avg_wait,
       MIN(wait_time) AS min_wait,
       MAX(wait_time) AS max_wait
FROM er_patients;

-- Q4. Department-wise patients and average waiting time
SELECT department,
       COUNT(*) AS patients,
       ROUND(AVG(wait_time),2) AS avg_wait
FROM er_patients
GROUP BY department
ORDER BY patients DESC;

-- Q5. Admission rate (percentage of admitted patients)
SELECT ROUND(100 * SUM(admitted) / COUNT(*), 2) AS admission_rate_pct
FROM er_patients;

-- Q6. Age group-wise patients and average waiting time
SELECT CASE
         WHEN age <= 12 THEN 'Child (0-12)'
         WHEN age <= 19 THEN 'Teen (13-19)'
         WHEN age <= 59 THEN 'Adult (20-59)'
         ELSE 'Senior (60+)'
       END AS age_group,
       COUNT(*) AS patients,
       ROUND(AVG(wait_time),2) AS avg_wait
FROM er_patients
GROUP BY age_group
ORDER BY patients DESC;

-- Q7. Busiest hours of the day
SELECT HOUR(admission_date) AS hour_of_day, COUNT(*) AS patients
FROM er_patients
GROUP BY hour_of_day
ORDER BY patients DESC
LIMIT 5;

-- Q8. Weekday-wise patient count
SELECT DAYNAME(admission_date) AS weekday, COUNT(*) AS patients
FROM er_patients
GROUP BY weekday, DAYOFWEEK(admission_date)
ORDER BY DAYOFWEEK(admission_date);

-- Q9. Month-wise patient count
SELECT MONTHNAME(admission_date) AS month_name, COUNT(*) AS patients
FROM er_patients
GROUP BY month_name, MONTH(admission_date)
ORDER BY MONTH(admission_date);

-- Q10. Average satisfaction score by department
SELECT department, ROUND(AVG(satisfaction),2) AS avg_satisfaction
FROM er_patients
WHERE satisfaction IS NOT NULL
GROUP BY department
ORDER BY avg_satisfaction DESC;

-- Q11. Patients who waited more than the overall average
SELECT COUNT(*) AS above_avg_wait
FROM er_patients
WHERE wait_time > (SELECT AVG(wait_time) FROM er_patients);

-- Q12. Rank departments by average wait using CTE and window function
WITH dept_wait AS (
    SELECT department, AVG(wait_time) AS avg_wait
    FROM er_patients
    GROUP BY department
)
SELECT department,
       ROUND(avg_wait,2) AS avg_wait,
       RANK() OVER (ORDER BY avg_wait DESC) AS wait_rank
FROM dept_wait;
