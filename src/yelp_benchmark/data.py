"""create a reproducible, coherent sample of the Yelp dataset"""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

import pandas as pd

YELP_FILES = {
    "business": "yelp_academic_dataset_business.json",
    "review": "yelp_academic_dataset_review.json",
    "user": "yelp_academic_dataset_user.json",
    "checkin": "yelp_academic_dataset_checkin.json",
    "tip": "yelp_academic_dataset_tip.json",
}

JsonObject = dict[str, Any]


def iter_jsonl(path: Path) -> Iterator[JsonObject]:
    """open one decoded object at a time without loading the whole file into memory."""

    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {path} on line {line_number}") from exc


def write_jsonl(path: Path, records: Iterable[JsonObject]) -> int:
    """write records as JSON Lines and return the number of written records"""

    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
    return count


def filter_jsonl(
    source: Path,
    destination: Path,
    predicate: Callable[[JsonObject], bool],
) -> tuple[int, set[str]]:
    """filter a JSONL file and return count plus encountered user IDs"""

    destination.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    user_ids: set[str] = set()
    with destination.open("w", encoding="utf-8") as output:
        for record in iter_jsonl(source):
            if not predicate(record):
                continue
            output.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
            user_id = record.get("user_id")
            if isinstance(user_id, str):
                user_ids.add(user_id)
    return count, user_ids


def validate_raw_files(data_dir: Path) -> dict[str, Path]:
    """return the expected dataset paths or raise a clear missing-file error"""

    paths = {name: data_dir / filename for name, filename in YELP_FILES.items()}
    missing = [path.name for path in paths.values() if not path.exists()]
    if missing:
        joined = "\n  - ".join(missing)
        raise FileNotFoundError(
            "Missing Yelp dataset files in "
            f"{data_dir}:\n  - {joined}\n"
            "Download the Yelp Open Dataset and extract all five JSON files there."
        )
    return paths


def sample_businesses(
    business_path: Path,
    fraction: float = 0.20,
    seed: int = 335,
) -> pd.DataFrame:
    """sample businesses using the same fraction and seed as the original project"""

    businesses = pd.read_json(business_path, lines=True)
    sample = businesses.sample(frac=fraction, random_state=seed).copy()
    return sample.sort_values("business_id").reset_index(drop=True)


def prepare_sample(
    data_dir: Path,
    output_dir: Path,
    fraction: float = 0.20,
    seed: int = 335,
) -> dict[str, int | float]:
    """Build related JSONL files while preserving business and user references.

    Sampling begins with businesses. Reviews and check-ins are filtered by sampled
    business IDs. Users are then filtered to those referenced by sampled reviews, and
    tips are restricted to both retained businesses and users.
    """

    paths = validate_raw_files(data_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    business_sample = sample_businesses(paths["business"], fraction=fraction, seed=seed)
    sampled_business_ids = set(business_sample["business_id"].astype(str))
    business_count = write_jsonl(
        output_dir / "business.jsonl",
        business_sample.to_dict(orient="records"),
    )

    temporary_reviews = output_dir / "_review_by_business.jsonl"
    review_initial_count, referenced_user_ids = filter_jsonl(
        paths["review"],
        temporary_reviews,
        lambda record: record.get("business_id") in sampled_business_ids,
    )

    retained_user_ids: set[str] = set()
    user_path = output_dir / "user.jsonl"
    with user_path.open("w", encoding="utf-8") as output:
        user_count = 0
        for record in iter_jsonl(paths["user"]):
            user_id = record.get("user_id")
            if user_id not in referenced_user_ids:
                continue
            output.write(json.dumps(record, ensure_ascii=False) + "\n")
            retained_user_ids.add(str(user_id))
            user_count += 1

    review_count, _ = filter_jsonl(
        temporary_reviews,
        output_dir / "review.jsonl",
        lambda record: record.get("user_id") in retained_user_ids,
    )
    temporary_reviews.unlink(missing_ok=True)

    checkin_count, _ = filter_jsonl(
        paths["checkin"],
        output_dir / "checkin.jsonl",
        lambda record: record.get("business_id") in sampled_business_ids,
    )
    tip_count, _ = filter_jsonl(
        paths["tip"],
        output_dir / "tip.jsonl",
        lambda record: (
            record.get("business_id") in sampled_business_ids
            and record.get("user_id") in retained_user_ids
        ),
    )

    summary: dict[str, int | float] = {
        "sample_fraction": fraction,
        "sample_seed": seed,
        "businesses": business_count,
        "reviews_before_user_validation": review_initial_count,
        "reviews": review_count,
        "users": user_count,
        "checkins": checkin_count,
        "tips": tip_count,
        "states_in_sample": int(business_sample["state"].nunique()),
        "mean_business_review_count": float(business_sample["review_count"].mean()),
    }
    (output_dir / "sample_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def clear_processed_data(output_dir: Path) -> None:
    """remove generated sample files while preserving the directory"""

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / ".gitkeep").touch()
