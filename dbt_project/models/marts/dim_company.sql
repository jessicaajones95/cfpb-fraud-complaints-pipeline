select distinct
    md5(coalesce(company, '')) as company_key,
    company
from {{ ref('stg_complaints') }}
