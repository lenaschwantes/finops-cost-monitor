-- costs should never be negative after staging filters
select *
from {{ ref('stg_billing') }}
where cost_usd < 0
