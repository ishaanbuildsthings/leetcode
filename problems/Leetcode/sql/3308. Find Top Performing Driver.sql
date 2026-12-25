-- Write your PostgreSQL query statement below
SELECT DISTINCT ON (v.fuel_type)
v.fuel_type,
d.driver_id,
ROUND(AVG(t.rating), 2) AS rating,
SUM(t.distance) AS distance

FROM Drivers d
JOIN Trips t ON t.vehicle_id = v.vehicle_id
JOIN Vehicles v ON v.driver_id = d.driver_id

GROUP BY v.fuel_type, d.driver_id, d.accidents ORDER BY v.fuel_type, rating DESC, distance DESC, d.accidents;