{% test rate_between_0_and_100(model, column_name) %}
-- A rate is a percentage, so it must sit between 0 and 100.
select *
from {{ model }}
where {{ column_name }} is null
   or {{ column_name }} < 0
   or {{ column_name }} > 100
{% endtest %}
