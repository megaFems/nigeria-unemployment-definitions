-- Every hand-typed NBS figure must point at a known report with a URL and a page.
-- Figures from reports with a text layer must also carry the exact text I matched on that page
-- (pipeline/verify_nbs_quotes.py checks that text against the PDF).
select figure_id
from {{ ref('stg_nbs_figures') }}
where report_url is null
   or method_code is null
   or coalesce(printed_page, pdf_page) is null
   or (text_layer and coalesce(trim(match_text), '') = '')
