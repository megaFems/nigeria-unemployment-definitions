# Same country, two unemployment rates

Nigeria's unemployment rate was **33.3% in Q4 2020** and **4.1% in Q1 2023**. Both numbers are correct.
In 2023 the National Bureau of Statistics (NBS) moved to the international (ILO) definition of work, so
the two figures answer different questions.

I wanted to know two things: what exactly does each number count, and how much of the drop comes from
the definition alone?

**Live dashboard:** https://nigeria-unemployment-definitions.streamlit.app
**Write-up:** [Nigeria's unemployment rate fell from 33.3% to 4.1%. So where did the unemployed go?](https://www.linkedin.com/pulse/nigerias-unemployment-rate-fell-from-333-41-so-where-did-oluwafemi-xnyce/)

![Headline chart: Nigeria's unemployment rate under each definition, 2018-2025](docs/headline_chart.png)

## The answer

**About 16 of the 29 points come from the hours rule alone, on NBS's own numbers.**

In its Q4 2020 report NBS published the same quarter under three rules, side by side. Same survey, same
69.7 million people in the labour force. Only the rule for "unemployed" changes:

![Q4 2020 under three definitions](docs/q4_2020_three_definitions.png)

| Who counts as unemployed (Q4 2020) | People | Rate |
|---|---|---|
| Did no work at all | 12,160,178 | **17.5%** |
| Did no work, or worked 1-19 hours (the published headline) | 23,187,389 | **33.3%** |
| Did no work, or worked 1-39 hours | 39,103,028 | 56.1% |

So moving from "under 20 hours" to "no work at all" takes the same quarter from 33.3% to 17.5%: a
15.8-point drop with nothing else changing. I recompute each rate from NBS's head counts, and a test fails
if any of them doesn't match what NBS printed.

The remaining gap, from 17.5% to 4.1%, mixes four things the published figures cannot separate: a wider
age range (15+ instead of 15-64), farming for one's own household being reported separately, a new
questionnaire with fieldwork spread across the year, and two years of real change. I don't split it.

**Why NBS changed the method, in its own words:** the new method was "informed by the need to produce
comparable labour statistics" and follows the ILO standard used by Nigeria's neighbours (NLFS press
release, 24 Aug 2023, pp1-2). NBS also notes that the 1-hour rule does not mean an hour of work a week is
enough to live on; living standards are measured through poverty and welfare statistics (NLFS Q2 2023, p26).

## What each number counts

| | Old NBS method (used until 2020), e.g. 33.3% in Q4 2020 | New NBS method (used from Q4 2022), e.g. 4.1% in Q1 2023 |
|---|---|---|
| **Working age** | 15-64 | 15 and above |
| **Counts as employed** | Worked 20 hours or more in the reference week (20-39 h = underemployed) | Worked for pay or profit for at least 1 hour in the last 7 days, or temporarily absent from such a job |
| **Counts as unemployed** | Available and looking for work, and did nothing or worked under 20 hours | Not employed, looked for paid work or tried to start a business in the past 4 weeks, and available within 2 weeks |
| **Labour force** | People aged 15-64 able and willing to work | Employed plus unemployed, aged 15+ |
| **Reference period** | The week before the interview | The last 7 days (job search: last 4 weeks) |
| **Farming for own household** | Not separated out | Reported as a separate group ("own-use producers of foodstuffs": 4.8% of working-age people in Q2 2023) |
| **Survey design** | 33,300 households in one quarterly round | Continuous fieldwork: 35,520 households a year, about 8,880 a quarter |
| **Source** | NBS Labor Force Statistics Q4 2020, pp6-8 | NBS NLFS press release 24 Aug 2023, pp1-2; NLFS Q2 2023, pp21-26 |

Every rate in the project carries one of six method codes, and each code has a written definition in
[`dbt/seeds/method_definitions.csv`](dbt/seeds/method_definitions.csv) and the dbt docs
([`dbt/models/metric_definitions.md`](dbt/models/metric_definitions.md)):

| Method code | In plain words |
|---|---|
| `nbs_pre2023_under20h` | NBS headline up to 2020: unemployed if you did no work or worked under 20 hours |
| `nbs_pre2023_combined` | NBS up to 2020: the headline unemployed plus everyone working 20-39 hours |
| `nbs_pre2023_zero_hours` | NBS's "international" rate on the 2020 survey: unemployed only if you did no work at all |
| `nbs_icls19` | NBS from Q4 2022 (ILO 2013 standard): 1 hour of paid work = employed |
| `ilo_microdata_icls19` | ILO's own processing of the NBS survey microdata (ILOSTAT) |
| `ilo_modelled` | ILO's modelled estimate (World Bank): a statistical model, not a survey |

The rule I hold the data to: **no rate is compared with another from a different method without a flag
and a written note.** Every comparison lives in `mart_rate_comparisons`, and a test enforces it.

## The dashboard

Live at https://nigeria-unemployment-definitions.streamlit.app. To run it locally:

```
.venv/Scripts/streamlit run dashboard/app.py
```

It shows the headline chart, the Q4 2020 breakdown, the definitions side by side, every comparison with
its cross-definition flag, and the caveats.

## How to run it

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # macOS/Linux: .venv/bin/...
.venv/Scripts/python run_pipeline.py
```

One command runs every step and stops at the first failure:

1. **Ingest:** ILOSTAT and World Bank APIs → `data/*.parquet`, with the download date on every row.
2. **Quote check:** every NBS figure I typed in is matched, word for word, against the cited page of the
   report PDF (`pipeline/verify_nbs_quotes.py`, needs `pdftotext` from Xpdf or Poppler).
3. **dbt build:** seeds, models and tests in DuckDB.
4. **Exports:** small CSVs in `dashboard/data/` for the dashboard.
5. **Chart images:** `docs/*.png` (needs Chrome or Edge; skip with `--no-images`).

`--no-download` rebuilds from the files already on disk.

The NBS reports are not in the repo because NBS states no open licence. To run the quote check, download
them into `data/raw/nbs/`:

| Report | Link |
|---|---|
| Labor Force Statistics: Unemployment and Underemployment Report (Q4 2020) | https://nigerianstat.gov.ng/download/1238 |
| Press Release on the NLFS, Q4 2022 & Q1 2023 (24 Aug 2023) | https://nigerianstat.gov.ng/download/1241367 |
| NLFS Q2 2023 | https://nigerianstat.gov.ng/download/1241429 |
| NLFS Q3 2023 | https://nigerianstat.gov.ng/download/1241455 |

## Tests

67 dbt tests plus the quote check. Any failure stops the run.

| What it checks | Where |
|---|---|
| Every rate carries a method label, a publisher and a full citation | `dbt/models/core/schema.yml` |
| Every method label has a written definition | relationships test to `method_definitions` |
| Every rate is between 0 and 100 | `tests/generic/rate_between_0_and_100.sql` |
| No comparison crosses methods without a flag and a note | `tests/assert_cross_method_comparisons_flagged.sql` |
| Every NBS figure has a report, a URL and a page; text-layer reports also need the exact quote | `tests/assert_every_nbs_figure_is_cited.sql` |
| Each quote appears on the cited PDF page and contains the figure | `pipeline/verify_nbs_quotes.py` (13 of 13) |
| Q4 2020 head counts add up to the labour force, and every published rate recomputes from them | `tests/assert_q4_2020_counts_add_up.sql` |
| ILO's processing of the survey is within 2.0 points of NBS's headline for the same period | `tests/assert_ilostat_lines_up_with_nbs.sql` |
| The World Bank and ILOSTAT copies of the ILO modelled series agree (known release gaps listed) | `tests/assert_worldbank_matches_ilostat_modelled.sql` |
| The headline figures (33.3, 17.5, 5.3, 4.1, 4.2, 5.0) are present with the right method | `tests/assert_known_headlines_present.sql` |

The Q4 2020 report is scanned images with no text layer, so I checked those figures by eye and rely on
the arithmetic test: the four hour bands must add up to exactly 69,675,468, and each published rate must
come back when recomputed and rounded to one decimal place.

## Caveats

- **The 17.5% comparison covers one quarter only (Q4 2020).** It uses the old 15-64 labour force, so it is
  not the 2023 definition. It isolates the hours rule and nothing else.
- **Two bodies, same survey, slightly different answers.** ILO's own processing of the NBS survey comes
  out about 1-1.5 points below NBS's headline (2022: 3.8% vs 5.3%; 2023: 3.1% vs 4.1%). ILOSTAT files these
  annual figures under a quarter, so the match is approximate. The published material doesn't explain the
  gap, so I don't guess at one. I set the test tolerance at 2.0 points and show the actual gap.
- **The grey line is a model.** The ILO modelled estimate is not a survey result. The World Bank's copy
  (updated 11 Nov 2026) and ILOSTAT's copy differ for 2021, 2024 and 2025 because they are different
  releases of the model.
- **Small differences inside NBS's own documents:** Q1 2023 employment-to-population ratio (76.7% in the
  press release, 76.6% in later tables); Q3 2023 LU2 (17.3% in the highlights, 17.0% in the table); Q4 2020
  underemployment hours ("20-29" in the highlights, "20-39" in the method and table). I use the table
  values, and where a figure is in the seed its note records the difference.
- **Release dates** for the Q2 and Q3 2023 reports come from the PDF creation dates, because the covers
  are images.
- No NBS figures between Q4 2020 and Q4 2022 are used.

## Project layout

```
pipeline/ingest.py              ILOSTAT + World Bank APIs -> parquet
pipeline/verify_nbs_quotes.py   NBS figures vs the cited PDF page
pipeline/make_charts.py         chart PNGs for this README
dbt/seeds/                      NBS figures, reports, method definitions, comparison pairs
dbt/models/staging/             one view per source
dbt/models/core/                fct_unemployment_rates: every rate, labelled with its method
dbt/models/marts/               definitions, Q4 2020 breakdown, comparisons, chart timeline
dbt/tests/                      the checks above
dashboard/                      Streamlit + Plotly app and its CSVs
run_pipeline.py                 one command for all of it
```

## Sources and licences

- **National Bureau of Statistics (NBS), Nigeria Labour Force Survey reports** (Q4 2020; Q4 2022 & Q1 2023
  press release; Q2 2023; Q3 2023). No open licence is stated, so I typed in only the headline figures I
  needed, each with its report, page and link. The PDFs are not redistributed.
- **ILOSTAT**, International Labour Organization: indicators UNE_DEAP_SEX_AGE_RT and UNE_2EAP_SEX_AGE_RT,
  licensed CC BY 4.0.
- **World Bank, World Development Indicators**: SL.UEM.TOTL.ZS, SL.TLF.TOTL.IN, SP.POP.TOTL, licensed
  CC BY 4.0.

Built with Python, DuckDB, dbt, Plotly and Streamlit.

---

© 2026 Foluso Oluwafemi. The code and write-up are shared for viewing; please ask before reusing them. Data sources keep their own licences, credited above.
