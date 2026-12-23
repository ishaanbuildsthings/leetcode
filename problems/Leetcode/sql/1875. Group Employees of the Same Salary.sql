-- Write your PostgreSQL query statement below
WITH sals AS (
SELECT salary
FROM Employees
GROUP BY salary
HAVING COUNT(*) >= 2
),
teams AS (
SELECT
a.salary,
COUNT(*) AS team_id
FROM sals AS a
JOIN sals AS b
ON b.salary <= a.salary
GROUP BY a.salary
)
SELECT
Employees.employee_id,
Employees.name,
Employees.salary,
teams.team_id
FROM Employees
JOIN teams
ON teams.salary = Employees.salary
ORDER BY teams.team_id, Employees.employee_id;