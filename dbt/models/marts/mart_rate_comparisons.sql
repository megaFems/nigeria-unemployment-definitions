-- Every comparison I make between two rates. A comparison across methods always carries a flag and a note.
select
    p.comparison_id,
    p.display_order,
    p.comparison_type,
    a.rate_id as rate_id_a,
    a.period as period_a,
    a.method_code as method_a,
    a.publisher as publisher_a,
    a.rate_pct as rate_a,
    b.rate_id as rate_id_b,
    b.period as period_b,
    b.method_code as method_b,
    b.publisher as publisher_b,
    b.rate_pct as rate_b,
    round(b.rate_pct - a.rate_pct, 2) as difference_pts,
    a.method_code <> b.method_code as is_cross_method,
    p.note
from {{ ref('comparison_pairs') }} as p
left join {{ ref('fct_unemployment_rates') }} as a on a.rate_id = p.rate_id_a
left join {{ ref('fct_unemployment_rates') }} as b on b.rate_id = p.rate_id_b
