-- NBS's Q4 2020 head counts must add up, and every published rate must come back exactly
-- when I recompute it from them and round to the one decimal place NBS printed.
with c as (
    select
        max(case when indicator = 'labour_force' then value end) as labour_force,
        max(case when indicator = 'persons_worked_40h_plus' then value end) as h40,
        max(case when indicator = 'persons_worked_20_39h' then value end) as h20,
        max(case when indicator = 'persons_worked_1_19h' then value end) as h1,
        max(case when indicator = 'persons_worked_0h' then value end) as h0,
        max(case when indicator = 'persons_unemployed' then value end) as unemployed,
        max(case when indicator = 'underemployment_rate' then value end) as underemployment_rate
    from {{ ref('stg_nbs_figures') }}
    where period = '2020Q4'
),
checks as (
    select 'hour bands add up to the labour force' as check_name,
           h40 + h20 + h1 + h0 = labour_force as passed from c
    union all
    select 'unemployed = worked 0 hours + worked 1-19 hours', h1 + h0 = unemployed from c
    union all
    select 'underemployment rate recomputes',
           round(100 * h20 / labour_force, 1) = underemployment_rate from c
)
select check_name from checks where not coalesce(passed, false)
union all
select 'rate does not recompute: ' || method_code
from {{ ref('mart_q4_2020_bridge') }}
where published_rate_pct is null
   or round(100 * persons_counted / labour_force, 1) <> published_rate_pct
