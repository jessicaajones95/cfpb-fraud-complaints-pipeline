# Audit-style insights: CFPB fraud complaints, Nov 1-3, 2026

**Scope and caveats:** 3 days of complaints (65,331 total, 24,154 fraud-flagged). Counts, not rates. Findings are observations to investigate, not conclusions.

## Finding 1: Duplicate records from an API date-window error (control failure)
- **Risk rating:** High
- **What happened:** The CFPB API treats the max date as inclusive, although its documentation says exclusive. I asked for each day plus one, so every file held two days' worth of complaints. The load produced 158,764 rows but only 99,552 distinct complaint IDs.
- **Why the first control missed it:** The source-count compares our rows to the API count for the same two-day window, so both numbers were wrong in the same way. It proved each file was complete for what we asked for, but not that each complaint appeared only once.
- **Remediation:** In `extract.py`, I set the min and max date to the same day in both `download_day` and `get_source_count`. After reloading, the table had 65,331 rows and 65,331 distinct complaint IDs.
- **Control now in place:** The `fact_complaint_id_unique` check in `dq_checks` subtracts the distinct complaint IDs from the total rows and fails if the result is above zero. A dbt uniqueness test also runs on `complaint_id`.

## Finding 2: Most "fraud" complaints are low-confidence
- **Risk rating:** Medium
- **Evidence:** Tier 3 (possible identity theft) is 23,567 of 24,154 fraud-flagged complaints, about 98%. Tier 1 (the clearest fraud signal) is 228.
- **Recommendation:** Report Tier 1 as the headline number and show Tier 2 and Tier 3 separately. A single combined "fraud" total would overstate confirmed fraud.

## Finding 3: Tier 1 complaints concentrate in a few companies
- **Risk rating:** Medium
- **Evidence:** PayPal (about 54) and Block (about 40) together account for roughly 40% of the 228 Tier 1 complaints. Banks such as Bank of America, Synchrony, JPMorgan and Citibank follow with 11 to 14 each.
- **Recommendation:** Treat this as a hypothesis to test on a longer period. These are counts, not rates, so large payment companies may simply have more customers. Compare against transaction or customer volume before drawing conclusions.

## Finding 4: Geographic pattern tracks population
- **Risk rating:** Low
- **Evidence:** California (31), Texas (24) and Florida (19) lead the Tier 1 complaints by state. One complaint has an unknown state.
- **Recommendation:** Normalize by population before comparing states. Without that, this chart mostly shows where more people live.

## Limitations
- Only 3 days of data, so patterns may not hold over a longer period.
- Complaints are consumer-reported and not verified as fraud by the CFPB.
- The tier mapping is my own classification of CFPB issue categories (see `docs/decisions.md`).