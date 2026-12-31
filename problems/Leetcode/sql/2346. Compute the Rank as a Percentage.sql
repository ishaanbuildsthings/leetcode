-- Write your PostgreSQL query statement below
SELECT
s.student_id,
s.department_id,
CASE
WHEN COUNT(*) = 1 THEN 0
ELSE ROUND(SUM(CASE WHEN s2.mark > s.mark THEN 1 ELSE 0 END) * 100.0 / (COUNT(*) - 1),2)
END AS percentage

FROM Students s
JOIN Students s2
ON s2.department_id = s.department_id
GROUP BY s.student_id, s.department_id;