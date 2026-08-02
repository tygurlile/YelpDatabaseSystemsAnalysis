DROP TABLE IF EXISTS checkin CASCADE;
DROP TABLE IF EXISTS tip CASCADE;
DROP TABLE IF EXISTS review CASCADE;
DROP TABLE IF EXISTS user_compliments CASCADE;
DROP TABLE IF EXISTS user_friends CASCADE;
DROP TABLE IF EXISTS user_review_type CASCADE;
DROP TABLE IF EXISTS user_rewards CASCADE;
DROP TABLE IF EXISTS user_attributes CASCADE;
DROP TABLE IF EXISTS business_hours CASCADE;
DROP TABLE IF EXISTS business_categories CASCADE;
DROP TABLE IF EXISTS business_attributes CASCADE;
DROP TABLE IF EXISTS business CASCADE;

CREATE TABLE business (
    business_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    address VARCHAR,
    city VARCHAR,
    state VARCHAR,
    postal_code VARCHAR,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    stars DOUBLE PRECISION,
    review_count INTEGER,
    is_open BOOLEAN
);

CREATE TABLE business_attributes (
    id BIGSERIAL PRIMARY KEY,
    business_id VARCHAR NOT NULL REFERENCES business (business_id) ON DELETE CASCADE,
    attribute VARCHAR NOT NULL,
    value VARCHAR
);

CREATE TABLE business_categories (
    id BIGSERIAL PRIMARY KEY,
    business_id VARCHAR NOT NULL REFERENCES business (business_id) ON DELETE CASCADE,
    category VARCHAR NOT NULL
);

CREATE TABLE business_hours (
    id BIGSERIAL PRIMARY KEY,
    business_id VARCHAR NOT NULL REFERENCES business (business_id) ON DELETE CASCADE,
    day VARCHAR NOT NULL,
    hours VARCHAR NOT NULL
);

CREATE TABLE user_attributes (
    user_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    review_count INTEGER,
    yelping_since TIMESTAMP,
    fans INTEGER,
    num_friends INTEGER,
    average_stars DOUBLE PRECISION
);

CREATE TABLE user_friends (
    user_id VARCHAR NOT NULL REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    friend_id VARCHAR NOT NULL REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, friend_id)
);

CREATE TABLE user_rewards (
    user_id VARCHAR NOT NULL REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    elite_year INTEGER NOT NULL,
    PRIMARY KEY (user_id, elite_year)
);

CREATE TABLE user_review_type (
    user_id VARCHAR PRIMARY KEY REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    useful INTEGER,
    funny INTEGER,
    cool INTEGER
);

CREATE TABLE user_compliments (
    user_id VARCHAR PRIMARY KEY REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    hot INTEGER,
    more INTEGER,
    profile INTEGER,
    cute INTEGER,
    list INTEGER,
    notes INTEGER,
    plain INTEGER,
    cool INTEGER,
    funny INTEGER,
    writer INTEGER,
    photos INTEGER
);

CREATE TABLE review (
    review_id VARCHAR PRIMARY KEY,
    user_id VARCHAR NOT NULL REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    business_id VARCHAR NOT NULL REFERENCES business (business_id) ON DELETE CASCADE,
    stars DOUBLE PRECISION,
    useful INTEGER,
    funny INTEGER,
    cool INTEGER,
    text TEXT,
    date TIMESTAMP
);

CREATE TABLE tip (
    id BIGSERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL REFERENCES user_attributes (user_id) ON DELETE CASCADE,
    business_id VARCHAR NOT NULL REFERENCES business (business_id) ON DELETE CASCADE,
    text TEXT,
    date TIMESTAMP,
    compliment_count INTEGER
);

CREATE TABLE checkin (
    id BIGSERIAL PRIMARY KEY,
    business_id VARCHAR NOT NULL REFERENCES business (business_id) ON DELETE CASCADE,
    date TIMESTAMP NOT NULL
);
