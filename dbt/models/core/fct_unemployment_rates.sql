-- One tidy table of every unemployment rate in this project.
-- (Download dates stay in the staging views, so the citations only change when the data does.)
-- Each row says which definition (method_code) produced it, who published it, and where it came from.
with nbs as (
    select
        figure_id as rate_id,
        period,
        period_grain,
        period_start,
        value as rate_pct,
        method_code,
        'NBS' as publisher,
        case when method_code = 'nbs_icls19' then '15+' else '15-64' end as age_range,
        method_code in ('nbs_pre2023_under20h', 'nbs_icls19') as is_nbs_headline,
        source_citation,
        note
    from {{ ref('stg_nbs_figures') }}
    where indicator = 'unemployment_rate'
),

ilo_survey as (
    -- Only rows ILO computed itself from the NBS Labour Force Survey microdata.
    select
        'ilo_microdata__' || period || '__' || age_range as rate_id,
        period,
        period_grain,
        period_start,
        rate_pct,
        'ilo_microdata_icls19' as method_code,
        'ILO (ILOSTAT)' as publisher,
        age_range,
        false as is_nbs_headline,
        'ILOSTAT ' || api_indicator || ', source ' || ilo_source_code || ', note ' || ilo_note_source
            || ' (CC BY 4.0)' as source_citation,
        case when ilo_note_indicator = 'I12:2984'
             then 'ILOSTAT note I12:2984 "Frequency: Annual": an annual figure filed under this quarter'
        end as note
    from {{ ref('stg_ilostat_unemployment') }}
    where ilo_source_code = 'BA:8313'
      and ilo_note_source = 'R1:3513'
      and series in ('survey_quarterly', 'survey_annual')
),

ilo_modelled as (
    select
        'ilo_modelled__' || period as rate_id,
        period,
        'year' as period_grain,
        period_start,
        value as rate_pct,
        'ilo_modelled' as method_code,
        'ILO (via World Bank WDI)' as publisher,
        '15+' as age_range,
        false as is_nbs_headline,
        'World Bank WDI ' || indicator_code || ' (modelled ILO estimate), last updated '
            || source_last_updated || ' (CC BY 4.0)' as source_citation,
        'Modelled estimate, not a survey result' as note
    from {{ ref('stg_worldbank_indicators') }}
    where indicator_code = 'SL.UEM.TOTL.ZS'
)

select * from nbs
union all
select * from ilo_survey
union all
select * from ilo_modelled
