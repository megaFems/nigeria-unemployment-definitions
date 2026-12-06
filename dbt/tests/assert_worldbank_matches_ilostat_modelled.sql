-- The World Bank republishes ILO's modelled series, and ILOSTAT publishes it directly.
-- The two copies must agree for every shared year, except the years listed in
-- var('known_modelled_release_gaps'), where the two sites carry different releases of the model.
-- A new disagreement in any other year stops the run.
with wb as (
    select year, value from {{ ref('stg_worldbank_indicators') }} where indicator_code = 'SL.UEM.TOTL.ZS'
),
ilo as (
    select cast(period as integer) as year, rate_pct
    from {{ ref('stg_ilostat_unemployment') }}
    where series = 'modelled_annual' and age_range = '15+'
),
shared as (
    select wb.year, wb.value as wb_value, ilo.rate_pct as ilo_value
    from wb join ilo using (year)
)
select year, wb_value, ilo_value
from shared
where abs(wb_value - ilo_value) > {{ var('rounding_tolerance_pts') }}
  and year not in ({{ var('known_modelled_release_gaps') | join(', ') }})
union all
select null, null, null where (select count(*) from shared) < 10
