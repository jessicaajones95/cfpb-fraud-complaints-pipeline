# CFPB Fraud Complaints Pipeline

Building an automated pipeline that ingests CFPB (Consumer Financial Protection Bureau) consumer complaints data via API into a PostgreSQL warehouse, with completed ingestion and load stages. While also implementing data quality checks with audit logging, and dashboards for fraud compliants trends and pipeline health.

> **Status: work in progress.** Phase 1 (extract and load) is complete. Next: dbt modeling, tests and CI, Tableau dashboards, governance documentation.

## What it does so far
- Downloads CFPB consumer complaints from the public API, one day at a time, with retries
- Compares each file's row count to the API's source count and reports mismatches
- Loads each file into a PostgreSQL `raw` table, keeping the source data as text and adding metadata (`source_file`, `source_day`, `loaded_at`)
- Loads are transactional and idempotent: re-running a day replaces its rows instead of duplicating them
- Logs each load in `audit.load_log`

## Tech stack
Python (requests, pandas, SQLAlchemy), PostgreSQL, Git/GitHub. Planned: dbt Core, pytest, GitHub Actions, Tableau.

## How it works
`CFPB API → src/extract.py → data/raw/*.csv → src/load.py → raw.complaints (+ audit.load_log)`

## Project structure
- `src/` Python extract and load scripts
- `sql/` schema and table creation scripts
- `docs/` API notes and (planned) data dictionary, risk register
- `dbt_project/`, `tests/` planned

## Run it locally
1. Clone the repo and create a virtual environment: `python3.12 -m venv .venv`, then `source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your PostgreSQL settings
4. Create the schemas and tables by running the files in `sql/` in order
5. `python src/extract.py` (set the date range in the settings at the top of the file)
6. `python src/load.py`

## Data source and limits
Public data from the CFPB Consumer Complaint Database. The export used here does not include consumer narratives. Source counts for past days can change after the fact, so each file is reconciled against the count taken at download time. [API notes](docs/api_notes.md) This project analyzes complaints; it does not detect fraud.

## Roadmap
- [x] Extract from the API with retries and reconciliation
- [x] Raw load with audit log, idempotent
- [ ] dbt staging and mart models, fraud category mapping
- [ ] Data quality checks, tests, CI
- [ ] Tableau dashboards
- [ ] Governance docs: data classification, risk register, read-only role