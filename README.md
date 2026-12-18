# CFPB Fraud Complaints: an audit-ready data product

A small data product that turns public CFPB consumer complaints into a trustworthy view of fraud-related complaints, with automated controls that show the numbers can be relied on.

This is **fraud complaint analytics, not fraud detection**. It describes what consumers reported, not confirmed fraud.

**Dashboards (Tableau Public)**
- [Fraud complaint insights](https://public.tableau.com/app/profile/jessica.jones3149/viz/CFPBFraudComplaintInsights/Dashboard1)
- [Data quality and reconciliation](https://public.tableau.com/app/profile/jessica.jones3149/viz/CFPBDataQuality/DataQuality)

## Key results (complaints received Nov 1-3, 2026)
- 65,331 complaints loaded; 24,154 map to a fraud tier.
- Tier 1 (clearest fraud signal): 228 complaints. Tier 3 (possible identity theft) is about 98% of the fraud-flagged total, so the dashboard leads with Tier 1.
- 6 control checks and 11 dbt tests, all passing.
- Findings are written up audit-style, with risk ratings, in [docs/insights.md](docs/insights.md).

## How it works
~~~
CFPB API -> Python extract -> PostgreSQL raw -> dbt staging -> dbt marts -> Tableau
                                  |                                |
                             audit.load_log                  dq_checks (controls)
~~~
- **Extract and load (Python):** downloads one file per day and loads it with an idempotent delete-then-insert in a single transaction.
- **Transform (dbt):** a star schema (`fact_complaints` plus company, date and issue dimensions) and a `fraud_complaints` mart for the dashboard.
- **Controls:** dbt tests plus a `dq_checks` model that reconciles loaded rows to the CFPB's own counts, checks uniqueness, and compares layers.

## Controls and governance
Everything is in [docs/governance](docs/governance):
- [Controls and risk register](docs/governance/controls_and_risk_register.md): risk, control, evidence, status, plus known gaps
- [Data dictionary](docs/governance/data_dictionary.md)
- [Data classification](docs/governance/data_classification.md) (public data)
- [Data quality summary](docs/governance/data_quality_summary.md)

### A control failure I found and fixed
The first load produced 158,764 rows but only 99,552 distinct complaint IDs. The CFPB API's maximum date is inclusive, despite its documentation, so each file held two days. The source-count check passed because it used the same wrong window. I fixed the date window and added a uniqueness control. See Finding 1 in [docs/insights.md](docs/insights.md).

## Run it yourself
Requires Python 3, PostgreSQL and a Tableau Public account (to view or edit the dashboards).

~~~
cp .env.example .env          # fill in your Postgres connection details
# create the database schemas and raw tables (run these two files in order,
# in any SQL client such as DBCode or psql, against a database named cfpb)
#   sql/00_create_schemas.sql
#   sql/01_create_raw_tables.sql
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
set -a; source .env; set +a
python src/extract.py
python src/load.py
cd dbt_project
dbt seed && dbt run && dbt test
~~~

## Limitations
- Only 3 days of data (Nov 1-3, 2026).
- Counts, not rates. Complaints are consumer-reported and not verified as fraud.
- The fraud tier mapping is my own classification (see [docs/decisions.md](docs/decisions.md)).
- Source counts are recorded at download time and can change later at the CFPB.
- The pipeline is run by hand. There is no scheduler or CI in v1.0.

## Tools
Python, PostgreSQL, dbt Core, Tableau Public.
