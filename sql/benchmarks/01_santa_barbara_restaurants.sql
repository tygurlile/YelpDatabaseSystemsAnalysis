-- Task 1: Restaurants in Santa Barbara with more than 200 sampled reviews.
SELECT
    b.name,
    b.address,
    b.city,
    b.state,
    b.stars,
    COUNT(r.review_id) AS review_count
FROM business AS b
JOIN business_categories AS bc USING (business_id)
JOIN review AS r USING (business_id)
WHERE b.city = 'Santa Barbara'
  AND bc.category = 'Restaurants'
GROUP BY b.business_id
HAVING COUNT(r.review_id) > 200
ORDER BY b.stars DESC, review_count DESC;
