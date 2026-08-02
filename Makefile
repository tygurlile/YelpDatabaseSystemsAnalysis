.PHONY: install services sample load-postgres load-mongo test lint clean-data

install:
	python -m pip install --upgrade pip
	python -m pip install -e ".[notebooks,dev]"

services:
	docker compose up -d

sample:
	yelp-benchmark prepare-sample

load-postgres:
	yelp-benchmark load-postgres

load-mongo:
	yelp-benchmark load-mongo

test:
	pytest

lint:
	ruff check .

clean-data:
	rm -rf data/processed/*
	touch data/processed/.gitkeep
