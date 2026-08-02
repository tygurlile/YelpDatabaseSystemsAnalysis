"""configuration loaded from environment variables or a local .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """runtime settings for data paths and database connections."""

    data_dir: Path
    processed_dir: Path
    sample_fraction: float
    sample_seed: int
    postgres_dsn: str
    mongodb_uri: str
    mongodb_database: str

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        settings = cls(
            data_dir=Path(os.getenv("YELP_DATA_DIR", "data/raw")).expanduser().resolve(),
            processed_dir=Path(os.getenv("YELP_PROCESSED_DIR", "data/processed"))
            .expanduser()
            .resolve(),
            sample_fraction=float(os.getenv("SAMPLE_FRACTION", "0.20")),
            sample_seed=int(os.getenv("SAMPLE_SEED", "335")),
            postgres_dsn=os.getenv(
                "POSTGRES_DSN",
                "postgresql://postgres:postgres@localhost:5432/yelp_db",
            ),
            mongodb_uri=os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
            mongodb_database=os.getenv("MONGODB_DATABASE", "yelp_db"),
        )
        if not 0 < settings.sample_fraction <= 1:
            raise ValueError("SAMPLE_FRACTION must be greater than 0 and at most 1.")
        return settings
