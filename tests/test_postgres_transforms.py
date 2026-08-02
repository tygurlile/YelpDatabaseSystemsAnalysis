from __future__ import annotations

from pathlib import Path

from yelp_benchmark.data import write_jsonl
from yelp_benchmark.postgres import (
    business_attribute_rows,
    business_category_rows,
    business_hour_rows,
    checkin_rows,
    user_friend_rows,
)


def test_business_normalization(tmp_path: Path) -> None:
    path = tmp_path / "business.jsonl"
    write_jsonl(
        path,
        [
            {
                "business_id": "b1",
                "attributes": {"OutdoorSeating": "True", "Parking": {"lot": True}},
                "categories": "Restaurants, Pizza",
                "hours": {"Monday": "10:0-20:0"},
            }
        ],
    )

    assert list(business_category_rows(path)) == [("b1", "Restaurants"), ("b1", "Pizza")]
    assert list(business_hour_rows(path)) == [("b1", "Monday", "10:0-20:0")]
    attributes = list(business_attribute_rows(path))
    assert ("b1", "OutdoorSeating", "True") in attributes
    assert ("b1", "Parking", "{'lot': True}") in attributes


def test_checkins_are_exploded(tmp_path: Path) -> None:
    path = tmp_path / "checkin.jsonl"
    write_jsonl(path, [{"business_id": "b1", "date": "2020-01-01 10:00:00, 2020-01-02 11:00:00"}])
    rows = list(checkin_rows(path))
    assert len(rows) == 2
    assert rows[0][0] == "b1"
    assert rows[0][1].year == 2020


def test_friend_edges_only_reference_retained_users(tmp_path: Path) -> None:
    path = tmp_path / "user.jsonl"
    write_jsonl(
        path,
        [
            {"user_id": "u1", "friends": "u2, outside"},
            {"user_id": "u2", "friends": "u1"},
        ],
    )
    assert list(user_friend_rows(path)) == [("u1", "u2"), ("u2", "u1")]
