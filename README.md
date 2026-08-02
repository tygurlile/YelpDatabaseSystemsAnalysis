# Yelp Database Benchmark: PostgreSQL vs. MongoDB

A data-engineering benchmark that compares a normalized PostgreSQL schema with a document-oriented
MongoDB model using a reproducible sample of the Yelp Open Dataset.

This project was completed for [UC Berkeley DATA 101 final project](https://data101.org/fa24/assignments/final-project/). The original assignment asked
teams to design a schema, load one workload into PostgreSQL and a non-relational system, build five
benchmark tasks, and compare performance, fitness, and developer ergonomics.

[Read the final report](docs/final-report.pdf) · [View the schema](docs/schema.md) · [See the measured results](results/benchmark_summary.csv)

> **Team project:** Keristy Huynh, Audrey Ko, Elena Lagrange, and Lily Oglesby. The final report
> credits all four authors; this repository does not claim that any one person completed the full project.

## Project at a glance

- **Dataset:** Yelp Open Dataset, sampled from the business entity and propagated to related records
- **Sampling:** 20% random business sample with seed `335`
- **Relational system:** PostgreSQL 17 with normalized tables, foreign keys, CTEs, window functions,
  query-plan analysis, and indexing experiments
- **Document system:** MongoDB 8 with JSON-like collections, text search, nested-field aggregation,
  materialization experiments, and execution statistics
- **Benchmark:** Three PostgreSQL tasks and two MongoDB tasks

![Reported benchmark runtimes](docs/images/benchmark-performance.png)

## Results

| Task | System | Baseline | Revised | Main change |
|---|---:|---:|---:|---|
| Santa Barbara restaurants | PostgreSQL | 178 ms | 173 ms | indexes and predicate pushdown |
| Philadelphia alcohol-serving businesses | PostgreSQL | 160 ms | 140 ms | CTE filtering before joins |
| Florida table-service check-ins | PostgreSQL | 208 ms | 177 ms | aggregate check-ins before joining |
| Cocktail review text search | MongoDB | 2,680 ms | 172 ms | compound text, rating, and date index |
| Doctor business open days | MongoDB | 46 ms | 56 ms | documents scanned fell from 30,069 to 731 |

The largest measured improvement came from MongoDB full-text indexing: runtime fell by about 94%,
while the number of documents examined dropped substantially. The doctor-hours task is also useful:
its index reduced document scans but did not improve runtime on the local sample, showing why query
optimization should consider both execution plans and repeated timing measurements.

These measurements describe one local environment and one sampled workload. They are not universal
rankings of PostgreSQL and MongoDB.

## Repository structure

```text
.
├── docs/                    Final report, ER diagram, and schema documentation
├── mongodb/                 Reusable MongoDB benchmark pipelines
├── notebooks/               Clean, presentation-ready analysis notebooks
├── results/                 Reported benchmark summary
├── sql/                     PostgreSQL schema, indexes, and benchmark queries
├── src/yelp_benchmark/      Sampling and database-loading package
├── tests/                   Unit tests for sampling and normalization logic
├── docker-compose.yml       Local PostgreSQL and MongoDB services
└── pyproject.toml           Python package and development dependencies
```

## Reproduce the project

### 1. Create the Python environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[notebooks,dev]"
cp .env.example .env
```

In VS Code, open the repository folder, install the recommended extensions, then choose
`.venv/bin/python` with **Python: Select Interpreter**.

### 2. Start PostgreSQL and MongoDB

The fastest reproducible option is Docker:

```bash
docker compose up -d
```

Local Homebrew installations also work; update `.env` if the connection strings differ.

### 3. Add the dataset

Download the [Yelp Open Dataset](https://www.yelp.com/dataset) and place its five JSON files in `data/raw/`. Raw and generated data
are excluded by `.gitignore` and must not be committed.

### 4. Prepare and load the sample

```bash
yelp-benchmark prepare-sample
yelp-benchmark load-postgres
yelp-benchmark load-mongo
```

The sampler streams the large review, user, check-in, and tip files instead of loading all records
into memory. It also validates user and business references before database insertion.

### 5. Run the analysis

Open the notebooks in order:

1. `notebooks/01_data_preparation.ipynb`
2. `notebooks/02_postgresql_benchmarks.ipynb`
3. `notebooks/03_mongodb_benchmarks.ipynb`

Use **Restart Kernel and Run All**. PostgreSQL queries are also stored as standalone `.sql` files so
they can be inspected without opening Jupyter.

## Engineering improvements in this version

The original course submission demonstrated the complete analysis but was tied to individual
machines. This portfolio version removes hard-coded usernames, passwords, and absolute paths;
deduplicates notebooks; separates SQL from presentation code; streams large JSONL files; adds
configuration through `.env`; supplies Docker services; and includes tests and linting.

## Data and attribution

The Yelp data is not redistributed. Follow Yelp's dataset terms when downloading and using it. The
course report and code were produced by the four-person team listed above. This repository does not
include Gradescope metadata, grades, student email addresses, or raw data.
