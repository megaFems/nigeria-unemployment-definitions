-- Every NBS figure I typed in by hand, joined to the report it came from.
select
    f.figure_id,
    f.period,
    {{ period_grain('f.period') }} as period_grain,
    {{ period_start('f.period') }} as period_start,
    f.indicator,
    f.value,
    f.unit,
    f.method_code,
    f.report_id,
    r.title as report_title,
    r.url as report_url,
    r.release_month,
    r.text_layer,
    f.printed_page,
    f.pdf_page,
    f.match_text,
    f.note,
    r.title
        || coalesce(', p' || cast(f.printed_page as varchar), ', PDF page ' || cast(f.pdf_page as varchar))
        || ' (' || r.url || ')' as source_citation
from {{ ref('nbs_figures') }} as f
left join {{ ref('nbs_reports') }} as r using (report_id)
