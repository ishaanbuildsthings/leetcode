-- Write your PostgreSQL query statement below
WITH ranges AS (
SELECT
student_id,
subject,
MIN(exam_date) AS earlyD,
MAX(exam_date) AS lateD
FROM Scores
GROUP BY student_id, subject
)

SELECT
ranges.student_id,
ranges.subject,
earlyE.score AS first_score,
lateE.score AS latest_score
FROM ranges
JOIN Scores AS earlyE
ON earlyE.student_id = ranges.student_id
AND earlyE.subject = ranges.subject
AND earlyE.exam_date = ranges.earlyD
JOIN Scores AS lateE
ON lateE.student_id = ranges.student_id
AND lateE.subject = ranges.subject
AND lateE.exam_date = ranges.lateD
WHERE lateE.score > earlyE.score
ORDER BY ranges.student_id, ranges.subject;