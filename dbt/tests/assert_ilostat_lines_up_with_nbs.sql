-- ILO's own processing of the NBS survey must sit within a stated tolerance of NBS's
-- headline for the same period. Also fails if there is nothing to compare, so it cannot pass empty.
with pairs as (
    select n.period, n.rate_pct as nbs_rate, i.rate_pct as ilo_rate
    from {{ ref('fct_unemployment_rates') }} as n
    join {{ ref('fct_unemployment_rates') }} as i
      on i.period = n.period
     and i.method_code = 'ilo_microdata_icls19'
     and i.age_range = '15+'
    where n.method_code = 'nbs_icls19'
)
select period, nbs_rate, ilo_rate, abs(nbs_rate - ilo_rate) as gap
from pairs
where abs(nbs_rate - ilo_rate) > {{ var('ilo_nbs_tolerance_pts') }}
union all
select 'fewer than 2 overlapping periods', null, null, null
where (select count(*) from pairs) < 2
