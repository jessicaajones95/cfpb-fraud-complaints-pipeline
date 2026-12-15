with issues as (
    select distinct issue, sub_issue
    from {{ ref('stg_complaints') }}
)

select
    md5(coalesce(i.issue, '') || '|' || coalesce(i.sub_issue, '')) as issue_key,
    i.issue,
    i.sub_issue,
    coalesce(m.fraud_category, 'Not fraud-related') as fraud_category,
    m.tier
from issues i
left join {{ ref('fraud_category_map') }} m
    on i.issue = m.issue
    and (m.sub_issue = i.sub_issue or m.sub_issue is null)