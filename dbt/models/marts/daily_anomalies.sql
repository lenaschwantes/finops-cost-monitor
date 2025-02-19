-- z-score anomaly detection per service+team
-- fix: nullif on stddev to avoid division by zero when service is new
--      (happened in airflow run on 02-19, new EKS service had < 7d history)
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
    case
        when nullif(baseline_stddev, 0) is not null
        then (cost_usd - baseline_avg) / baseline_stddev
        else null
    end                                                       as z_score,
    case
        when nullif(baseline_stddev, 0) is not null
         and abs((cost_usd - baseline_avg) / baseline_stddev) > 2.5
        then true
        else false
    end                                                       as is_anomaly
from stats
where baseline_avg is not null
