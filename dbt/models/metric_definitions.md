{% docs __overview__ %}
# Same country, two unemployment rates

Nigeria's unemployment rate was **33.3% in Q4 2020** and **4.1% in Q1 2023**. Both numbers are correct.
They answer different questions, because NBS changed its definition in 2023 to follow the international
(ILO) standard.

I wrote this project to show exactly what each number counts, and to measure the part of the gap that
comes from the definition alone where the published data allows it.

- `fct_unemployment_rates`: every rate, labelled with the definition that produced it and its source.
- `mart_metric_definitions`: the written definition behind each label.
- `mart_q4_2020_bridge`: one quarter, one survey, three definitions.
- `mart_rate_comparisons`: every comparison I make, with cross-definition comparisons flagged.
- `mart_headline_timeline`: the rows behind the headline chart.
{% enddocs %}

{% docs method_code %}
The definition that produced this rate. Never compare two rates with different method codes without saying so.

| method_code | In plain words |
|---|---|
| `nbs_pre2023_under20h` | NBS headline up to 2020. You are unemployed if you did no work **or worked under 20 hours** in the reference week. Ages 15-64. |
| `nbs_pre2023_combined` | NBS, up to 2020: the headline unemployed **plus** everyone working 20-39 hours. NBS labelled it "OLD Nigeria" in the Q4 2020 report. |
| `nbs_pre2023_zero_hours` | NBS's "international" rate on the 2020 survey: unemployed only if you did **no work at all**. Same survey and labour force as the headline. |
| `nbs_icls19` | NBS headline from Q4 2022, following the 2013 ILO standard (19th ICLS). You are employed if you worked **at least 1 hour** for pay or profit in the last 7 days. Ages 15+. |
| `ilo_microdata_icls19` | ILO's own processing of the NBS Labour Force Survey microdata, published in ILOSTAT. Same international standard as `nbs_icls19`. |
| `ilo_modelled` | ILO's modelled estimate, published by the World Bank. A statistical model, not a survey result. |
{% enddocs %}

{% docs metric_employed %}
**Employed.**
Before 2023 (NBS): worked 20 hours or more in the reference week. People working 20-39 hours were
"underemployed" and those working 40+ were "fully employed".
From Q4 2022 (NBS, ILO standard): worked for pay or profit for at least 1 hour in the last 7 days, or was
temporarily absent from such a job (for example on leave).
Sources: NBS Labor Force Statistics Q4 2020, pp6-7; NBS NLFS press release 24 Aug 2023, pp1-2;
NBS NLFS Q2 2023, p22.
{% enddocs %}

{% docs metric_unemployed %}
**Unemployed.**
Before 2023 (NBS): available and looking for work, and did nothing or worked under 20 hours in the
reference week.
From Q4 2022 (NBS, ILO standard): not employed, took a step to find paid work or start a business in the
past 4 weeks, and available to start within 2 weeks.
Sources: NBS Labor Force Statistics Q4 2020, p7; NBS NLFS Q2 2023, pp22 and 24.
{% enddocs %}

{% docs metric_labour_force %}
**Labour force** (the denominator of every unemployment rate).
Before 2023: people aged 15-64 who are able and willing to work.
From Q4 2022: employed plus unemployed, aged 15 and above.
Unemployment rate = 100 x unemployed / labour force, under both methods.
Sources: NBS Labor Force Statistics Q4 2020, pp6-7; NBS NLFS Q2 2023, pp21 and 23.
{% enddocs %}

{% docs metric_age_range %}
**Age range.** NBS used 15-64 before 2023 and uses 15 and above from Q4 2022. ILOSTAT publishes both 15+
and 15-64 for its own processing; this project uses 15+ for ILO series unless stated.
{% enddocs %}

{% docs metric_reference_period %}
**Reference period.** Both NBS methods ask about the week before the interview (the last 7 days). From
Q4 2022 job search is asked about the past 4 weeks, and fieldwork runs continuously through the year
(35,520 households a year, about 8,880 a quarter) instead of one quarterly round (33,300 households).
Sources: NBS Labor Force Statistics Q4 2020, p8; NBS NLFS Q2 2023, p26.
{% enddocs %}

{% docs metric_own_use %}
**Own-use food production.** From Q4 2022 NBS reports people who grow food or rear livestock mainly for
their own household as a separate group ("own-use producers of foodstuffs", 4.8% of the working-age
population in Q2 2023), apart from work for pay or profit. The pre-2023 reports did not separate them.
Sources: NBS NLFS press release 24 Aug 2023, p2; NBS NLFS Q2 2023, pp5, 22-23.
{% enddocs %}

{% docs nbs_stated_reason %}
**Why NBS changed the method, in its own words.** NBS adopted the 19th ICLS resolution and the latest ILO
model questionnaire "informed by the need to produce comparable labour statistics", in line with
Nigeria's neighbours and international best practice (NLFS press release, 24 Aug 2023, pp1-2). NBS also
notes that the 1-hour benchmark "is not to say that working an hour a week is sufficient"; living
standards are measured by poverty and other welfare statistics (NLFS Q2 2023, p26).
{% enddocs %}
