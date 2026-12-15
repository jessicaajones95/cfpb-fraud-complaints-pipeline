select distinct
    date_received as date_key,
    extract(year from date_received) as year,
    extract(month from date_received) as month,
    trim(to_char(date_received, 'Day')) as day_of_week
from {{ ref('stg_complaints') }}
where date_received is not null