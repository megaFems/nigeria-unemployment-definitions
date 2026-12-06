-- No rate is compared across methods without a flag.
-- Fails if a comparison mixes definitions but is not flagged, is typed as "same method",
-- has no written note, or points at a rate that does not exist.
select *
from {{ ref('mart_rate_comparisons') }}
where rate_a is null
   or rate_b is null
   or is_cross_method is null
   or (method_a <> method_b and not is_cross_method)
   or (is_cross_method and comparison_type = 'same_method_over_time')
   or (not is_cross_method and comparison_type <> 'same_method_over_time')
   or (is_cross_method and coalesce(trim(note), '') = '')
