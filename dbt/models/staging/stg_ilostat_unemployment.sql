-- ILOSTAT rows for Nigeria, both sexes, for the two adult age ranges I use.
select
    series,
    api_indicator,
    time as period,
    {{ period_grain('time') }} as period_grain,
    {{ period_start('time') }} as period_start,
    case classif1
        when 'AGE_YTHADULT_YGE15' then '15+'
        when 'AGE_YTHADULT_Y15-64' then '15-64'
    end as age_range,
    obs_value as rate_pct,
    source as ilo_source_code,
    note_source as ilo_note_source,
    note_indicator as ilo_note_indicator,
    obs_status as ilo_obs_status,
    cast(download_date as date) as download_date
from {{ source('raw', 'ilostat_unemployment') }}
where ref_area = 'NGA'
  and sex = 'SEX_T'
  and classif1 in ('AGE_YTHADULT_YGE15', 'AGE_YTHADULT_Y15-64')
  and obs_value is not null
