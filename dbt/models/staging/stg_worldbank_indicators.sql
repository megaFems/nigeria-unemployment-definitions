-- World Bank WDI series for Nigeria, one row per indicator and year.
select
    indicator_code,
    indicator_name,
    year,
    cast(year as varchar) as period,
    make_date(year, 1, 1) as period_start,
    cast(value as double) as value,
    source_last_updated,
    cast(download_date as date) as download_date
from {{ source('raw', 'worldbank_indicators') }}
where country_iso3 = 'NGA'
  and value is not null
