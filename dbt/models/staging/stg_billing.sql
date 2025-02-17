select
    "date"::date            as billing_date,
    service,
    team,
    cost_usd::numeric(12,4) as cost_usd,
    region,
    account_id,
    _dlt_load_id             as load_id
from {{ source('raw', 'billing_records') }}
where cost_usd > 0
