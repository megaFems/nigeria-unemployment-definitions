-- The written definition behind every method code, for the README and the dashboard.
select
    d.*,
    (select count(*) from {{ ref('fct_unemployment_rates') }} as f where f.method_code = d.method_code) as rate_rows
from {{ ref('method_definitions') }} as d
