-- Task 1 optimization: reduce rows before the final join.
WITH santa_barbara_restaurants AS (
    SELECT b.business_id, b.name, b.address, b.city, b.state, b.stars
    FROM business AS b
    JOIN business_categories AS bc USING (business_id)
    WHERE b.city = 'Santa Barbara'
      AND bc.category = 'Restaurants'
),
review_counts AS (
    SELECT business_id, COUNT(*) AS review_count
    FROM review
    GROUP BY business_id
    HAVING COUNT(*) > 200
)
SELECT
    b.name,
    b.address,
    b.city,
    b.state,
    b.stars,
    r.review_count
FROM santa_barbara_restaurants AS b
JOIN review_counts AS r USING (business_id)
ORDER BY b.stars DESC, r.review_count DESC;
