-- z-score anomaly detection per service+team
with base as (
    select
        billing_date,
        service,
        team,
        sum(cost_usd) as cost_usd
    from {{ ref('stg_billing') }}
    group by 1, 2, 3
),
stats as (
    select
        *,
        avg(cost_usd) over (
            partition by service, team
            order by billing_date
            rows between 7 preceding and 1 preceding
        ) as baseline_avg,
        stddev(cost_usd) over (
            partition by service, team
            order by billing_date
            rows between 7 preceding and 1 preceding
        ) as baseline_stddev
    from base
)
select
    billing_date,
    service,
    team,
    cost_usd,
    baseline_avg,
    baseline_stddev,
    -- BUG HERE: will divide by zero when baseline_stddev = 0
    (cost_usd - baseline_avg) / baseline_stddev as z_score,
    case
        when abs((cost_usd - baseline_avg) / baseline_stddev) > 2.5
        then true else false
    end as is_anomaly
from stats
where baseline_avg is not null
