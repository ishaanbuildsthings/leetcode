-- Write your PostgreSQL query statement below
SELECT
first_name,
type,
TO_CHAR(duration * INTERVAL '1 second', 'HH24:MI:SS') AS duration_formatted
FROM (
(
SELECT c.first_name, calls.type, calls.duration
FROM Calls calls
JOIN Contacts c ON c.id = calls.contact_id
WHERE calls.type = 'incoming'
ORDER BY calls.duration DESC
LIMIT 3
)
UNION ALL
(
SELECT c.first_name, calls.type, calls.duration
FROM Calls calls
JOIN Contacts c ON c.id = calls.contact_id
WHERE calls.type = 'outgoing'
ORDER BY calls.duration DESC
LIMIT 3
)
) mx
ORDER BY type DESC, duration DESC, first_name DESC;