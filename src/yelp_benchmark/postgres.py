"""load the processed Yelp sample into a normalized PostgreSQL schema"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from .data import iter_jsonl


def execute_sql_file(connection: Any, path: Path) -> None:
    """Execute a SQL file as one transaction."""

    sql = path.read_text(encoding="utf-8")
    with connection.cursor() as cursor:
        cursor.execute(sql)
    connection.commit()


def batched(rows: Iterable[Sequence[Any]], size: int = 5_000) -> Iterator[list[Sequence[Any]]]:
    batch: list[Sequence[Any]] = []
    for row in rows:
        batch.append(row)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch


def insert_batches(
    connection: Any,
    statement: str,
    rows: Iterable[Sequence[Any]],
    batch_size: int = 5_000,
) -> int:
    """insert rows in bounded-memory batches and return the inserted count."""

    inserted = 0
    with connection.cursor() as cursor:
        for batch in batched(rows, batch_size):
            cursor.executemany(statement, batch)
            inserted += len(batch)
    connection.commit()
    return inserted


def _nested_attribute_value(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, (dict, list)):
        return repr(value)
    return str(value)


def business_rows(path: Path) -> Iterator[tuple[Any, ...]]:
    for row in iter_jsonl(path):
        yield (
            row["business_id"],
            row.get("name"),
            row.get("address"),
            row.get("city"),
            row.get("state"),
            row.get("postal_code"),
            row.get("latitude"),
            row.get("longitude"),
            row.get("stars"),
            row.get("review_count"),
            bool(row.get("is_open")),
        )


def business_attribute_rows(path: Path) -> Iterator[tuple[str, str, str | None]]:
    for row in iter_jsonl(path):
        attributes = row.get("attributes") or {}
        for attribute, value in attributes.items():
            yield row["business_id"], attribute, _nested_attribute_value(value)


def business_category_rows(path: Path) -> Iterator[tuple[str, str]]:
    for row in iter_jsonl(path):
        for category in (row.get("categories") or "").split(","):
            category = category.strip()
            if category:
                yield row["business_id"], category


def business_hour_rows(path: Path) -> Iterator[tuple[str, str, str]]:
    for row in iter_jsonl(path):
        for day, hours in (row.get("hours") or {}).items():
            yield row["business_id"], day, hours


def user_rows(path: Path) -> Iterator[tuple[Any, ...]]:
    for row in iter_jsonl(path):
        friends = [friend for friend in (row.get("friends") or "").split(",") if friend]
        yield (
            row["user_id"],
            row.get("name"),
            row.get("review_count"),
            row.get("yelping_since"),
            row.get("fans"),
            len(friends),
            row.get("average_stars"),
        )


def user_friend_rows(path: Path) -> Iterator[tuple[str, str]]:
    """yield friendship edges where both users are present in the retained sample."""

    retained_user_ids = {str(row["user_id"]) for row in iter_jsonl(path)}
    for row in iter_jsonl(path):
        user_id = str(row["user_id"])
        for friend_id in (row.get("friends") or "").split(","):
            friend_id = friend_id.strip()
            if friend_id and friend_id in retained_user_ids:
                yield user_id, friend_id


def user_reward_rows(path: Path) -> Iterator[tuple[str, int]]:
    for row in iter_jsonl(path):
        for year in (row.get("elite") or "").split(","):
            if year.strip():
                yield row["user_id"], int(year)


def user_review_type_rows(path: Path) -> Iterator[tuple[Any, ...]]:
    for row in iter_jsonl(path):
        yield row["user_id"], row.get("useful"), row.get("funny"), row.get("cool")


def user_compliment_rows(path: Path) -> Iterator[tuple[Any, ...]]:
    fields = (
        "compliment_hot",
        "compliment_more",
        "compliment_profile",
        "compliment_cute",
        "compliment_list",
        "compliment_note",
        "compliment_plain",
        "compliment_cool",
        "compliment_funny",
        "compliment_writer",
        "compliment_photos",
    )
    for row in iter_jsonl(path):
        yield (row["user_id"], *(row.get(field, 0) for field in fields))


def review_rows(path: Path) -> Iterator[tuple[Any, ...]]:
    for row in iter_jsonl(path):
        yield (
            row["review_id"],
            row["user_id"],
            row["business_id"],
            row.get("stars"),
            row.get("useful"),
            row.get("funny"),
            row.get("cool"),
            row.get("text"),
            row.get("date"),
        )


def tip_rows(path: Path) -> Iterator[tuple[Any, ...]]:
    for row in iter_jsonl(path):
        yield (
            row["user_id"],
            row["business_id"],
            row.get("text"),
            row.get("date"),
            row.get("compliment_count"),
        )


def checkin_rows(path: Path) -> Iterator[tuple[str, datetime]]:
    for row in iter_jsonl(path):
        for date_string in (row.get("date") or "").split(", "):
            if date_string:
                yield row["business_id"], datetime.fromisoformat(date_string)


def load_postgres(dsn: str, processed_dir: Path, schema_path: Path) -> dict[str, int]:
    """create the schema and load every processed entity."""

    required_entities = ("business", "user", "review", "tip", "checkin")
    required = [processed_dir / f"{entity}.jsonl" for entity in required_entities]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Processed sample is incomplete. Run `yelp-benchmark prepare-sample` first.\n"
            + "\n".join(missing)
        )

    business_path = processed_dir / "business.jsonl"
    user_path = processed_dir / "user.jsonl"
    review_path = processed_dir / "review.jsonl"
    tip_path = processed_dir / "tip.jsonl"
    checkin_path = processed_dir / "checkin.jsonl"

    counts: dict[str, int] = {}
    import psycopg

    with psycopg.connect(dsn) as connection:
        execute_sql_file(connection, schema_path)
        counts["business"] = insert_batches(
            connection,
            """INSERT INTO business
               (business_id, name, address, city, state, postal_code, latitude, longitude,
                stars, review_count, is_open)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            business_rows(business_path),
        )
        counts["business_attributes"] = insert_batches(
            connection,
            "INSERT INTO business_attributes (business_id, attribute, value) VALUES (%s, %s, %s)",
            business_attribute_rows(business_path),
        )
        counts["business_categories"] = insert_batches(
            connection,
            "INSERT INTO business_categories (business_id, category) VALUES (%s, %s)",
            business_category_rows(business_path),
        )
        counts["business_hours"] = insert_batches(
            connection,
            "INSERT INTO business_hours (business_id, day, hours) VALUES (%s, %s, %s)",
            business_hour_rows(business_path),
        )
        counts["user_attributes"] = insert_batches(
            connection,
            """INSERT INTO user_attributes
               (user_id, name, review_count, yelping_since, fans, num_friends, average_stars)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            user_rows(user_path),
        )
        counts["user_friends"] = insert_batches(
            connection,
            "INSERT INTO user_friends (user_id, friend_id) VALUES (%s, %s)",
            user_friend_rows(user_path),
        )
        counts["user_rewards"] = insert_batches(
            connection,
            """
            INSERT INTO user_rewards (user_id, elite_year)
            VALUES (%s, %s)
            ON CONFLICT (user_id, elite_year) DO NOTHING
            """,
            user_reward_rows(user_path),
        )
        counts["user_review_type"] = insert_batches(
            connection,
            "INSERT INTO user_review_type (user_id, useful, funny, cool) VALUES (%s, %s, %s, %s)",
            user_review_type_rows(user_path),
        )
        counts["user_compliments"] = insert_batches(
            connection,
            """INSERT INTO user_compliments
               (user_id, hot, more, profile, cute, list, notes, plain, cool, funny, writer, photos)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            user_compliment_rows(user_path),
        )
        counts["review"] = insert_batches(
            connection,
            """INSERT INTO review
               (review_id, user_id, business_id, stars, useful, funny, cool, text, date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            review_rows(review_path),
        )
        counts["tip"] = insert_batches(
            connection,
            """INSERT INTO tip
               (user_id, business_id, text, date, compliment_count)
               VALUES (%s, %s, %s, %s, %s)""",
            tip_rows(tip_path),
        )
        counts["checkin"] = insert_batches(
            connection,
            "INSERT INTO checkin (business_id, date) VALUES (%s, %s)",
            checkin_rows(checkin_path),
        )
    return counts
