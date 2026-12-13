SELECT g1.user_id, g1.gender
FROM Genders g1
ORDER BY
(SELECT COUNT(*)
FROM Genders g2
WHERE g2.gender = g1.gender
AND g2.user_id <= g1.user_id),
CASE g1.gender
WHEN 'female' THEN 1
WHEN 'other' THEN 2
WHEN 'male' THEN 3
END;