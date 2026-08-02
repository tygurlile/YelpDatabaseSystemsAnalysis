"""Comand-line interface for reproducibility"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import Settings
from .data import prepare_sample
from .mongo import load_mongo
from .postgres import load_postgres


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare and load the Yelp benchmark dataset.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("prepare-sample", help="Create the coherent 20%% Yelp sample.")
    subparsers.add_parser("load-postgres", help="Create and populate the PostgreSQL schema.")
    subparsers.add_parser("load-mongo", help="Replace and populate MongoDB collections.")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = Settings.from_env()

    if args.command == "prepare-sample":
        result = prepare_sample(
            settings.data_dir,
            settings.processed_dir,
            settings.sample_fraction,
            settings.sample_seed,
        )
    elif args.command == "load-postgres":
        schema_path = Path(__file__).resolve().parents[2] / "sql" / "schema.sql"
        result = load_postgres(settings.postgres_dsn, settings.processed_dir, schema_path)
    else:
        result = load_mongo(
            settings.mongodb_uri,
            settings.mongodb_database,
            settings.processed_dir,
        )

    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
