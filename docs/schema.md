# PostgreSQL Schema

The relational implementation separates repeating and nested Yelp fields into linked tables.
The original diagram is available as [`er-diagram.pdf`](er-diagram.pdf).

```mermaid
erDiagram
    BUSINESS ||--o{ BUSINESS_ATTRIBUTES : has
    BUSINESS ||--o{ BUSINESS_CATEGORIES : has
    BUSINESS ||--o{ BUSINESS_HOURS : has
    BUSINESS ||--o{ REVIEW : receives
    BUSINESS ||--o{ TIP : receives
    BUSINESS ||--o{ CHECKIN : records

    USER_ATTRIBUTES ||--o{ USER_FRIENDS : follows
    USER_ATTRIBUTES ||--|| USER_REVIEW_TYPE : summarizes
    USER_ATTRIBUTES ||--|| USER_COMPLIMENTS : receives
    USER_ATTRIBUTES ||--o{ USER_REWARDS : earns
    USER_ATTRIBUTES ||--o{ REVIEW : writes
    USER_ATTRIBUTES ||--o{ TIP : writes

    BUSINESS {
        varchar business_id PK
        varchar name
        varchar city
        varchar state
        float stars
        int review_count
        boolean is_open
    }
    REVIEW {
        varchar review_id PK
        varchar user_id FK
        varchar business_id FK
        float stars
        text text
        timestamp date
    }
    USER_ATTRIBUTES {
        varchar user_id PK
        varchar name
        int review_count
        timestamp yelping_since
        int fans
        int num_friends
        float average_stars
    }
```
