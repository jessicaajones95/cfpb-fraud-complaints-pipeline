# Data dictionary

Source: CFPB Consumer Complaint Database (public API), complaints received Nov 1-3, 2026.

## mart.fact_complaints (grain: one consumer complaint, identified by complaint_id)
| Column | Description |
|---|---|
| complaint_id | CFPB's unique ID for the complaint. Unique and never null (tested). |
| date_key | Date the CFPB received the complaint. Links to dim_date. |
| company_key | Hash of the company name. Links to dim_company. |
| issue_key | Hash of issue and sub-issue. Links to dim_issue. |
| date_sent_to_company | Date the CFPB sent the complaint to the company. |
| product, sub_product | Product category the consumer complained about. |
| state, zip_code | Consumer's state and ZIP code (kept as text). ZIP is partly masked by the CFPB. |
| tags | CFPB tags such as Older American or Servicemember. |
| submitted_via | Channel the complaint was submitted through (web, phone, and so on). |
| company_response_to_consumer | How the company responded. |
| company_public_response | The company's optional public response. |
| is_timely_response | Whether the company responded on time. |
| source_file, source_day | Which downloaded file and day the row came from (lineage). |
| loaded_at | When the row was loaded. |

## mart.dim_issue
| Column | Description |
|---|---|
| issue_key | Hash of issue and sub-issue. |
| issue, sub_issue | CFPB issue categories. |
| fraud_category | My fraud classification from the mapping seed. "Not fraud-related" if unmapped. |
| tier | 1 = clearest fraud signal, 2 = identity theft / fraud protection, 3 = possible identity theft. Null if not fraud-related. |

## mart.dim_company
| Column | Description |
|---|---|
| company_key | Hash of the company name. |
| company | Company name as reported by the CFPB. |

## mart.dim_date
| Column | Description |
|---|---|
| date_key | Calendar date. |
| year, month, day_of_week | Date attributes. |

## mart.fraud_complaints (the table behind the dashboard)
Complaints whose issue maps to a fraud tier. One row per complaint. Columns: complaint_id, date_received, day_of_week, company, issue, sub_issue, fraud_category, tier, product, state, submitted_via, is_timely_response.

## mart.dq_checks (the table behind the data quality page)
| Column | Description |
|---|---|
| check_name | Name of the control check. |
| layer | Where the check runs (staging or mart). |
| expected | Value the control expects. |
| actual | Value found. |
| status | PASS or FAIL. |
