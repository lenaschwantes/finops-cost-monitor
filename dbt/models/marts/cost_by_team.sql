select
    billing_date,
    team,
    sum(cost_usd)                                         as total_cost_usd,
    avg(sum(cost_usd)) over (
        partition by team
        order by billing_date
        rows between 6 preceding and current row
    )                                                     as rolling_7d_avg
from {{ ref('stg_billing') }}
group by 1, 2
