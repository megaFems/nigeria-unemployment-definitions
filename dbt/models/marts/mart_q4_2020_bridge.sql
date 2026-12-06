-- Q4 2020: one survey, one labour force, three published definitions.
-- I recompute each rate from NBS's own head counts and keep the published value beside it.
with counts as (
    select
        max(case when indicator = 'labour_force' then value end) as labour_force,
        max(case when indicator = 'persons_worked_40h_plus' then value end) as worked_40h_plus,
        max(case when indicator = 'persons_worked_20_39h' then value end) as worked_20_39h,
        max(case when indicator = 'persons_worked_1_19h' then value end) as worked_1_19h,
        max(case when indicator = 'persons_worked_0h' then value end) as worked_0h
    from {{ ref('stg_nbs_figures') }}
    where period = '2020Q4' and unit = 'persons'
),

published as (
    select method_code, indicator, value as published_rate_pct, source_citation
    from {{ ref('stg_nbs_figures') }}
    where period = '2020Q4' and unit = 'percent'
      and indicator in ('unemployment_rate', 'unemployment_plus_underemployment_rate')
),

rules as (
    select 1 as display_order, 'nbs_pre2023_zero_hours' as method_code,
           'Did no work at all' as counted_as_unemployed,
           worked_0h as persons_counted
    from counts
    union all
    select 2, 'nbs_pre2023_under20h', 'Did no work, or worked 1-19 hours',
           worked_0h + worked_1_19h
    from counts
    union all
    select 3, 'nbs_pre2023_combined', 'Did no work, or worked 1-39 hours',
           worked_0h + worked_1_19h + worked_20_39h
    from counts
)

select
    r.display_order,
    r.method_code,
    d.short_label,
    r.counted_as_unemployed,
    cast(r.persons_counted as bigint) as persons_counted,
    cast(c.labour_force as bigint) as labour_force,
    round(100 * r.persons_counted / c.labour_force, 2) as computed_rate_pct,
    p.published_rate_pct,
    round(p.published_rate_pct - (select published_rate_pct from published
                                  where method_code = 'nbs_pre2023_under20h'), 1) as pts_vs_headline,
    p.source_citation
from rules as r
cross join counts as c
left join published as p using (method_code)
left join {{ ref('method_definitions') }} as d using (method_code)
order by r.display_order
