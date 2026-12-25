{% macro hash_key(columns) -%}
sha1(concat_ws('||', {% for c in columns %}upper(trim(coalesce({{ c }}::varchar, '^^'))){{ ", " if not loop.last }}{% endfor %}))
{%- endmacro %}

{% macro hash_diff(columns) -%}
sha1(concat_ws('||', {% for c in columns %}trim(coalesce({{ c }}::varchar, '^^')){{ ", " if not loop.last }}{% endfor %}))
{%- endmacro %}
