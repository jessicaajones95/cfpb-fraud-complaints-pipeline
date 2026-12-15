select
    complaint_id,
    date_received as date_key,
    md5(coalesce(company, '')) as company_key,
    md5(coalesce(issue, '') || '|' || coalesce(sub_issue, '')) as issue_key,
    date_sent_to_company,
    product,
    sub_product,
    state,
    zip_code,
    tags,
    submitted_via,
    company_response_to_consumer,
    company_public_response,
    is_timely_response,
    source_file,
    source_day,
    loaded_at
from {{ ref('stg_complaints') }}