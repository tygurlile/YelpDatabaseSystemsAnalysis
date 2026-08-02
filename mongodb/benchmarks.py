"""MongoDB benchmark pipelines used in the final project."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pymongo.database import Database
else:
    Database = Any


def cocktail_review_query(database: Database[dict[str, Any]], indexed: bool = True):
    """Find recent high-rated reviews that mention cocktails."""

    reviews = database["review"]
    start_date = datetime(2020, 1, 1)

    if indexed:
        reviews.create_index(
            [("text", "text"), ("stars", 1), ("date", -1)],
            name="review_text_stars_date",
        )
        filter_document = {
            "$text": {"$search": "cocktail"},
            "stars": {"$gte": 4},
            "date": {"$gte": start_date},
        }
    else:
        if "review_text_stars_date" in reviews.index_information():
            reviews.drop_index("review_text_stars_date")
        filter_document = {
            "text": {"$regex": "cocktail", "$options": "i"},
            "stars": {"$gte": 4},
            "date": {"$gte": start_date},
        }

    return reviews.find(
        filter_document,
        {"text": 1, "stars": 1, "date": 1},
    ).sort("date", -1)


def doctor_open_days_pipeline() -> list[dict[str, Any]]:
    """Aggregate open days and appointment requirements for doctor businesses."""

    return [
        {"$match": {"categories": {"$regex": "Doctor", "$options": "i"}}},
        {
            "$project": {
                "days": {"$objectToArray": "$hours"},
                "by_appointment_only": "$attributes.ByAppointmentOnly",
            }
        },
        {"$unwind": "$days"},
        {
            "$group": {
                "_id": "$days.k",
                "appointment_optional": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$by_appointment_only", "False"]},
                            1,
                            0,
                        ]
                    }
                },
                "appointment_only": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$by_appointment_only", "True"]},
                            1,
                            0,
                        ]
                    }
                },
                "total": {"$sum": 1},
            }
        },
        {"$sort": {"appointment_optional": -1, "total": -1}},
    ]


def create_business_index(database: Database[dict[str, Any]]) -> str:
    """Create the index evaluated for the doctor-hours pipeline."""

    return database["business"].create_index(
        [("categories", 1), ("hours", 1)],
        name="categories_hours_index",
    )
