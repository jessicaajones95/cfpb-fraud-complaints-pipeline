select
    f.complaint_id,
    f.date_key as date_received,
    d.day_of_week,
    c.company,
    i.issue,
    i.sub_issue,
    i.fraud_category,
    i.tier,
    f.product,
    f.state,
    f.submitted_via,
    f.is_timely_response
from {{ ref('fact_complaints') }} f
join {{ ref('dim_issue') }} i on f.issue_key = i.issue_key
join {{ ref('dim_company') }} c on f.company_key = c.company_key
join {{ ref('dim_date') }} d on f.date_key = d.date_key
where i.tier is not null