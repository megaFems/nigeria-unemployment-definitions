-- The headline figures the project is built around must be present with the right
-- definition attached. Guards against an accidental edit to the seed.
with expected (period, method_code, rate_pct) as (
    values
        ('2020Q4', 'nbs_pre2023_under20h', 33.3),
        ('2020Q4', 'nbs_pre2023_zero_hours', 17.5),
        ('2022Q4', 'nbs_icls19', 5.3),
        ('2023Q1', 'nbs_icls19', 4.1),
        ('2023Q2', 'nbs_icls19', 4.2),
        ('2023Q3', 'nbs_icls19', 5.0)
)
select e.*
from expected as e
left join {{ ref('fct_unemployment_rates') }} as f
  on f.period = e.period and f.method_code = e.method_code and f.rate_pct = e.rate_pct
where f.rate_id is null
