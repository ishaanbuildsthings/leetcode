-- Write your PostgreSQL query statement below
SELECT FLOOR(SUM(CASE WHEN session_status = 'stop' THEN EXTRACT(EPOCH FROM status_time) ELSE -1 * EXTRACT(EPOCH FROM status_time) END) / 86400)::int AS total_uptime_days
FROM Servers;