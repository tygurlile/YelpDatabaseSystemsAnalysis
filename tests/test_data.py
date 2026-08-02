from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from yelp_benchmark.data import filter_jsonl, sample_businesses, write_jsonl


def test_write_and_filter_jsonl(tmp_path: Path) -> None:
    source = tmp_path / "source.jsonl"
    output = tmp_path / "output.jsonl"
    records = [
        {"business_id": "a", "user_id": "u1"},
        {"business_id": "b", "user_id": "u2"},
    ]
    assert write_jsonl(source, records) == 2

    count, users = filter_jsonl(source, output, lambda row: row["business_id"] == "b")
    assert count == 1
    assert users == {"u2"}
    assert json.loads(output.read_text().strip())["business_id"] == "b"


def test_business_sampling_is_reproducible(tmp_path: Path) -> None:
    business_path = tmp_path / "business.jsonl"
    pd.DataFrame(
        {
            "business_id": [f"b{i}" for i in range(10)],
            "state": ["CA"] * 10,
            "review_count": list(range(10)),
        }
    ).to_json(business_path, orient="records", lines=True)

    first = sample_businesses(business_path, fraction=0.2, seed=335)
    second = sample_businesses(business_path, fraction=0.2, seed=335)
    assert first["business_id"].tolist() == second["business_id"].tolist()
    assert len(first) == 2
