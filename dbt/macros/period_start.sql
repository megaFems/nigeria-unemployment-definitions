{#- Turn a period label ('2023Q1' or '2023') into the first day of that period. -#}
{% macro period_start(col) -%}
case
    when length({{ col }}) = 6 and substr({{ col }}, 5, 1) = 'Q'
        then make_date(cast(substr({{ col }}, 1, 4) as integer),
                       (cast(substr({{ col }}, 6, 1) as integer) - 1) * 3 + 1, 1)
    when length({{ col }}) = 4
        then make_date(cast({{ col }} as integer), 1, 1)
end
{%- endmacro %}

{% macro period_grain(col) -%}
case when length({{ col }}) = 6 then 'quarter' when length({{ col }}) = 4 then 'year' end
{%- endmacro %}
