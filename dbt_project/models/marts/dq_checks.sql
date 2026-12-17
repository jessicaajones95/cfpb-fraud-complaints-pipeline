select
    'source_count_match_' || s.source_day::text as check_name,
    'staging' as layer,
    s.source_count as expected,
    count(c.complaint_id) as actual,
    case
        when count(c.complaint_id) = s.source_count then 'PASS'
        else 'FAIL'
    end as status
from {{ ref('source_counts') }} s
left join {{ ref('stg_complaints') }} c
    on c.source_day = s.source_day
group by s.source_day, s.source_count

union all

select
    'fact_complaint_id_unique' as check_name,
    'mart' as layer,
    0 as expected,
    count(*) - count(distinct complaint_id) as actual,
    case
        when count(*) - count(distinct complaint_id) = 0 then 'PASS'
        else 'FAIL'
    end as status
from {{ ref('fact_complaints') }}

union all

select
    'fact_rows_match_staging' as check_name,
    'mart' as layer,
    (select count(*) from {{ ref('stg_complaints') }}) as expected,
    (select count(*) from {{ ref('fact_complaints') }}) as actual,
    case
        when (select count(*) from {{ ref('stg_complaints') }})
           = (select count(*) from {{ ref('fact_complaints') }}) then 'PASS'
        else 'FAIL'
    end as status

union all

select
    'fraud_rows_have_tier' as check_name,
    'mart' as layer,
    0 as expected,
    count(*) as actual,
    case when count(*) = 0 then 'PASS' else 'FAIL' end as status
from {{ ref('fraud_complaints') }}
where tier is null
