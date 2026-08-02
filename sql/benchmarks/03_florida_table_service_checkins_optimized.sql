-- Task 3 optimization: aggregate check-ins before joining.
WITH eligible_businesses AS (
    SELECT b.business_id, b.name, b.address, b.stars
    FROM business AS b
    JOIN business_attributes AS ba USING (business_id)
    WHERE b.state = 'FL'
      AND ba.attribute = 'RestaurantsTableService'
      AND ba.value = 'True'
),
checkin_summary AS (
    SELECT
        business_id,
        COUNT(*) AS num_checkins,
        MIN(date) AS earliest_checkin,
        MAX(date) AS most_recent_checkin
    FROM checkin
    GROUP BY business_id
)
SELECT
    b.name,
    b.address,
    b.stars,
    c.num_checkins,
    c.earliest_checkin,
    c.most_recent_checkin
FROM eligible_businesses AS b
JOIN checkin_summary AS c USING (business_id)
ORDER BY b.stars DESC, c.num_checkins DESC;
