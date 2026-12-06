-- The rows behind the headline chart: each series on one timeline, labelled by definition.
select
    f.rate_id,
    f.period,
    f.period_grain,
    f.period_start,
    f.rate_pct,
    f.method_code,
    d.short_label as series_label,
    f.publisher,
    f.age_range,
    f.is_nbs_headline,
    f.period_start >= {{ period_start("'" ~ var('method_change_period') ~ "'") }} as is_after_method_change,
    f.source_citation,
    f.note
from {{ ref('fct_unemployment_rates') }} as f
left join {{ ref('method_definitions') }} as d using (method_code)
-- NBS rates use NBS's own age range; ILO series use 15+. ILO's survey series is kept at
-- quarterly grain only, because its annual rows repeat the same values.
where (f.publisher = 'NBS' or f.age_range = '15+')
  and not (f.method_code = 'ilo_microdata_icls19' and f.period_grain = 'year')
  and f.period_start >= date '2014-01-01'
