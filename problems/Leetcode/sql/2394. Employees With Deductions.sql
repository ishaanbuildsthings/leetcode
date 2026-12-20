-- Write your PostgreSQL query statement below
SELECT e.employee_id
FROM Employees e
LEFT JOIN (
SELECT employee_id,
SUM(CEIL(EXTRACT(EPOCH FROM (out_time-in_time)) / 60)) AS t
FROM Logs
GROUP BY employee_id) l ON e.employee_id = l.employee_id
WHERE COALESCE(l.t, 0) < (e.needed_hours * 60);