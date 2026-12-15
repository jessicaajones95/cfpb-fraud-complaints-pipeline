# CFPB Complaint API Notes

## Base URL
https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/

## Parameters the script uses
- format=csv
- no_aggs=true
- date_received_min
- date_received_max

## Date parameters
- date_received_min: inclusive (returns date >= min)
- date_received_max: inclusive. The Swagger description says exclusive, but testing showed otherwise: a request with max = day + 1 returned two days of data. Use the same date for min and max to get one day.

## Export limits I found
- One-day CSV export (2026-11-01 to 2026-11-02): worked, 9.6 MB, 33,505 lines including the header
- One-week CSV export: returned a 4-byte file containing only "size", unusable

## JSON response
- Path to records: hits.hits[]._source
- Keys in one record: complaint_id, date_received, date_sent_to_company, product, sub_product, issue, sub_issue, company, state, zip_code, tags, timely, company_response, company_public_response, submitted_via
- Source count field: hits.total.value
- Freshness fields: _meta.last_updated, _meta.is_data_stale, _meta.has_data_issue
- Format=json produced a 404 error, since json is the default its not needed in the code. Format=csv is only needed for the export. Confirmed this with: curl -s -o /dev/null -w "%{http_code}\n" "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/?format=json&size=1&no_aggs=true&date_received_min=2026-11-01&date_received_max=2026-11-02"

## CSV export
- Header row: Date received,Product,Sub-product,Issue,Sub-issue,Company public response,Company,State,ZIP code,Tags,Submitted via,Date sent to company,Company response to consumer,Timely response?,Complaint ID
- Columns: 15
- 2026-11-01 to 2026-11-02 (two days, since max is inclusive): 9.6 MB, 33,505 lines (33,504 data rows), API count: 33,504 (matches).
- 2026-12-03 recheck of the same window: API count was 33,509 (33,504 on 2026-12-02) and the CSV rows are 33,509. The source data continues to change after the fact (possibly late-arriving complaints), so reconcile against the count taken at download time.