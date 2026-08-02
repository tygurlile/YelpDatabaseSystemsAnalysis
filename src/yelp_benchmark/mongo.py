"""load processed Yelp JSONL files into MongoDB collections."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

from .data import iter_jsonl


def batched_documents(
    documents: Iterable[dict[str, Any]], size: int = 5_000
) -> Iterator[list[dict[str, Any]]]:
    batch: list[dict[str, Any]] = []
    for document in documents:
        batch.append(document)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch


def convert_dates(entity: str, document: dict[str, Any]) -> dict[str, Any]:
    """Convert ISO date strings to BSON-compatible datetimes."""

    converted = dict(document)
    if entity in {"review", "tip"} and isinstance(converted.get("date"), str):
        converted["date"] = datetime.fromisoformat(converted["date"])
    if entity == "user" and isinstance(converted.get("yelping_since"), str):
        converted["yelping_since"] = datetime.fromisoformat(converted["yelping_since"])
    return converted


def replace_collection(
    collection: Any,
    documents: Iterable[dict[str, Any]],
    batch_size: int = 5_000,
) -> int:
    """Replace a collection using bounded-memory insert batches."""

    collection.drop()
    count = 0
    for batch in batched_documents(documents, batch_size):
        collection.insert_many(batch, ordered=False)
        count += len(batch)
    return count


def load_mongo(uri: str, database_name: str, processed_dir: Path) -> dict[str, int]:
    """Load the five processed entities as document collections."""

    entities = ("business", "review", "user", "checkin", "tip")
    missing = [entity for entity in entities if not (processed_dir / f"{entity}.jsonl").exists()]
    if missing:
        raise FileNotFoundError(
            "Processed sample is incomplete. Run `yelp-benchmark prepare-sample` first. "
            f"Missing: {', '.join(missing)}"
        )

    counts: dict[str, int] = {}
    from pymongo import MongoClient

    with MongoClient(uri) as client:
        database = client[database_name]
        for entity in entities:
            documents = (
                convert_dates(entity, document)
                for document in iter_jsonl(processed_dir / f"{entity}.jsonl")
            )
            counts[entity] = replace_collection(database[entity], documents)
    return counts
