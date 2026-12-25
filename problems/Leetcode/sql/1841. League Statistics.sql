-- Write your PostgreSQL query statement below
WITH first AS (
SELECT
home_team_id AS idx,
home_team_goals AS g1,
away_team_goals AS g2
FROM Matches

UNION ALL

SELECT
away_team_id AS idx,
away_team_goals AS g1,
home_team_goals AS g2
FROM Matches
)

SELECT
t.team_name,
COUNT(*) AS matches_played,
SUM(
CASE
WHEN first.g1 > first.g2 THEN 3
WHEN first.g1 = first.g2 THEN 1
ELSE 0
END
) AS points,
SUM(first.g1) AS goal_for,
SUM(first.g2) AS goal_against,
SUM(first.g1) - SUM(first.g2) AS goal_diff
FROM Teams t
JOIN first
ON first.idx = t.team_id
GROUP BY t.team_id, t.team_name
ORDER BY points DESC, goal_diff DESC, t.team_name;