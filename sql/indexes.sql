-- Indexes evaluated in the benchmark notebooks.
CREATE INDEX IF NOT EXISTS idx_business_city
    ON business (city);

CREATE INDEX IF NOT EXISTS idx_business_state
    ON business (state);

CREATE INDEX IF NOT EXISTS idx_business_categories_category_business
    ON business_categories (category, business_id);

CREATE INDEX IF NOT EXISTS idx_business_attributes_key_value_business
    ON business_attributes (attribute, value, business_id);

CREATE INDEX IF NOT EXISTS idx_review_business
    ON review (business_id);

CREATE INDEX IF NOT EXISTS idx_review_user_date
    ON review (user_id, date);

CREATE INDEX IF NOT EXISTS idx_checkin_business_date
    ON checkin (business_id, date);
