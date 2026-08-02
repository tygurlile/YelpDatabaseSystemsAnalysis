-- Task 2 optimization: predicate pushdown through focused CTEs.
WITH eligible_businesses AS (
    SELECT DISTINCT b.business_id, b.name, b.address, b.stars
    FROM business AS b
    JOIN business_categories AS bc USING (business_id)
    WHERE b.city = 'Philadelphia'
      AND bc.category IN ('Bars', 'Wine Bars', 'Beer Bar', 'Cocktail Bars')
),
eligible_reviews AS (
    SELECT r.business_id, r.user_id
    FROM review AS r
    WHERE r.date >= DATE '2021-01-01'
),
credible_users AS (
    SELECT user_id
    FROM user_review_type
    WHERE useful >= 10
)
SELECT DISTINCT b.name, b.address, b.stars
FROM eligible_businesses AS b
JOIN eligible_reviews AS r USING (business_id)
JOIN credible_users AS u USING (user_id)
ORDER BY b.stars DESC, b.name;
