-- Task 3: Check-in volume and range for Florida restaurants with table service.
SELECT DISTINCT
    b.name,
    b.address,
    b.stars,
    COUNT(c.business_id) OVER (PARTITION BY b.business_id) AS num_checkins,
    MIN(c.date) OVER (PARTITION BY b.business_id) AS earliest_checkin,
    MAX(c.date) OVER (PARTITION BY b.business_id) AS most_recent_checkin
FROM business AS b
JOIN business_attributes AS ba USING (business_id)
JOIN checkin AS c USING (business_id)
WHERE b.state = 'FL'
  AND ba.attribute = 'RestaurantsTableService'
  AND ba.value = 'True'
ORDER BY b.stars DESC, num_checkins DESC;
