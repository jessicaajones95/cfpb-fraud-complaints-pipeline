select
    complaint_id,
    cast(date_received as date) as date_received,
    cast(date_sent_to_company as date) as date_sent_to_company,
    product,
    sub_product,
    issue,
    sub_issue,
    company,
    state,
    zip_code,
    tags,
    submitted_via,
    company_response_to_consumer,
    company_public_response,
    cast(timely_response as boolean) as is_timely_response,
    source_file,
    source_day,
    loaded_at
from {{ source('raw', 'complaints') }}


