select
    billing_date,
    service,
    sum(cost_usd)                                         as total_cost_usd,
    avg(sum(cost_usd)) over (
        partition by service
        order by billing_date
        rows between 6 preceding and current row
    )                                                     as rolling_7d_avg
from {{ ref('stg_billing') }}
group by 1, 2
