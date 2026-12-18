# Data quality summary

Latest results of the `dq_checks` model (Nov 1-3, 2026 load, 65,331 complaints). Dashboard: https://public.tableau.com/app/profile/jessica.jones3149/viz/CFPBDataQuality/DataQuality

| Check | Layer | Expected | Actual | Status |
|-------|-------|----------|--------|--------|
| source_count_match_2026-11-01 | staging | 6,974 | 6,974 | PASS |
| source_count_match_2026-11-02 | staging | 25,335 | 25,335 | PASS |
| source_count_match_2026-11-03 | staging | 33,022 | 33,022 | PASS |
| fact_complaint_id_unique | mart | 0 | 0 | PASS |
| fact_rows_match_staging | mart | 65,331 | 65,331 | PASS |
| fraud_rows_have_tier | mart | 0 | 0 | PASS |

dbt tests: 11 of 11 passing (uniqueness, not-null and relationship checks).

## Incident
A date-window error caused duplicate records on the first load (158,764 rows, 99,552 distinct complaint IDs). It was found by a manual uniqueness query, traced to the API's inclusive maximum date and fixed. The uniqueness check was then added to `dq_checks`. See `docs/insights.md`, Finding 1.

## Limits
- Only 3 days of data.
- Source counts are taken at download time and can change later at the CFPB.
- Known control gaps are listed in `controls_and_risk_register.md`.
