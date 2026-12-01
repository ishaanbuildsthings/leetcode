-- Write your PostgreSQL query statement below
WITH sub AS (
SELECT
employee_id,
DATE_TRUNC('week', meeting_date) AS start,
SUM(duration_hours) AS tot
FROM meetings
GROUP BY employee_id, DATE_TRUNC('week', meeting_date)
),
heavy AS (
SELECT employee_id, COUNT(*) AS meeting_heavy_weeks
FROM sub
WHERE tot > 20
GROUP BY employee_id
HAVING COUNT(*) >= 2
)
SELECT
e.employee_id,
e.employee_name,
e.department,
h.meeting_heavy_weeks
FROM heavy h
JOIN employees e ON e.employee_id = h.employee_id
ORDER BY h.meeting_heavy_weeks DESC, e.employee_name ASC;