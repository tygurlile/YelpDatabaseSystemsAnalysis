-- Task 2: Philadelphia alcohol-serving businesses with recent reviews
-- from users who have received at least 10 useful votes.
SELECT DISTINCT b.name, b.address, b.stars
FROM business AS b
JOIN business_categories AS bc USING (business_id)
JOIN review AS r USING (business_id)
JOIN user_attributes AS u USING (user_id)
JOIN user_review_type AS urt USING (user_id)
WHERE b.city = 'Philadelphia'
  AND bc.category IN ('Bars', 'Wine Bars', 'Beer Bar', 'Cocktail Bars')
  AND r.date >= DATE '2021-01-01'
  AND urt.useful >= 10
ORDER BY b.stars DESC, b.name;
