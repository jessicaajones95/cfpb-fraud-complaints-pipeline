# Controls and risk register

Format: risk -> control -> evidence. Evidence is as of the Nov 1-3, 2026 load (65,331 complaints).

| ID | Risk | Control | Type | Evidence | Status |
|----|------|---------|------|----------|--------|
| C1 | Incomplete load: a day's complaints are missing or partly loaded | `source_count_match_<day>` in `dq_checks` compares rows loaded to the CFPB's own count for that day | Detective | 6,974 / 25,335 / 33,022 expected = loaded | PASS |
| C2 | Duplicate complaints inflate counts | `fact_complaint_id_unique` in `dq_checks` plus dbt `unique` test on `complaint_id` | Detective | 0 duplicates; 65,331 rows = 65,331 distinct IDs | PASS |
| C3 | Rows lost or added between staging and the mart | `fact_rows_match_staging` in `dq_checks` | Detective | 65,331 = 65,331 | PASS |
| C4 | Fact rows point to a company, issue or date that does not exist (orphans) | dbt `relationships` tests on `company_key`, `issue_key`, `date_key` | Detective | 3 of 3 tests pass | PASS |
| C5 | Missing or blank keys break joins | dbt `not_null` and `unique` tests on all dimension keys and `complaint_id` | Detective | 11 of 11 dbt tests pass | PASS |
| C6 | A fraud-dashboard row has no fraud tier | `fraud_rows_have_tier` in `dq_checks` | Detective | 0 rows without a tier | PASS |
| C7 | Reloading a file double-counts it | Idempotent load: each file is deleted then reinserted in one transaction | Preventive | Re-running the load gave the same row counts | In place |
| C8 | No record of what was loaded and when | `audit.load_log` records each load | Detective | Entry per loaded file | In place |
| C9 | Credentials exposed in the repository | `.env` is git-ignored; `.env.example` holds blank placeholders only | Preventive | No secrets in git history | In place |

## Known gaps (not yet controlled)
| Gap | Risk | Planned |
|-----|------|---------|
| Failed loads are not written to `audit.load_log` | A failed load leaves no record | Log failures and a status column |
| Source counts are stored as a manually created seed | Seed could be mistyped or go stale | Persist source counts automatically at download time |
| No schema-drift check | A new or renamed API field could go unnoticed | Add column-list check at load |
| No check for unmapped issue categories | New CFPB issues would silently show as "Not fraud-related" | Add a test listing unmapped issues |
| Source counts change over time for the same date window | Reconciliation compares against a count taken at download time | Documented in `docs/api_notes.md`; record download date with the count |
| Pipeline is run by hand, not scheduled | No automatic detection if a run is skipped | Out of scope for v1.0 |
