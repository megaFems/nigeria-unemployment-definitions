"""Streamlit dashboard: Same country, two unemployment rates.

Run from the repository root:
    .venv/Scripts/streamlit run dashboard/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import charts  # noqa: E402

st.set_page_config(page_title="Same country, two unemployment rates", layout="wide")

st.markdown(
    f"""
    <style>
      .block-container {{max-width: 1180px; padding-top: 2rem;}}
      .stat {{background: white; border: 1px solid {charts.GRID}; border-radius: 10px; padding: 14px 18px;}}
      .stat .v {{font-size: 2.1rem; font-weight: 700; line-height: 1.1;}}
      .stat .l {{color: {charts.INK_2}; font-size: 0.9rem;}}
      .swatch {{display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:6px;}}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Same country, two unemployment rates")
st.markdown(
    "Nigeria's unemployment rate was **33.3% in Q4 2020** and **4.1% in Q1 2023**. Both numbers are correct. "
    "In 2023 the National Bureau of Statistics (NBS) moved to the international (ILO) definition of work, "
    "so the two figures answer different questions. I built this to show exactly what each one counts."
)


def stat(col, value: str, label: str, colour: str) -> None:
    col.markdown(
        f"<div class='stat'><div class='v' style='color:{charts.INK}'>"
        f"<span class='swatch' style='background:{colour}'></span>{value}</div>"
        f"<div class='l'>{label}</div></div>",
        unsafe_allow_html=True,
    )


c1, c2, c3 = st.columns(3)
stat(c1, "33.3%", "Q4 2020, old NBS method: did no work, or worked under 20 hours", charts.PLUM)
stat(c2, "17.5%", "Q4 2020, same survey and people: did no work at all", charts.PLUM)
stat(c3, "4.1%", "Q1 2023, new NBS method (used from Q4 2022): did no paid work, searched, available", charts.TEAL)

st.plotly_chart(charts.headline_chart(), use_container_width=True, theme=None)

st.subheader("How much of the drop is the definition?")
left, right = st.columns([3, 2])
with left:
    st.plotly_chart(charts.bridge_chart(), use_container_width=True, theme=None)
with right:
    st.markdown(
        """
        In its Q4 2020 report NBS published the same quarter under three rules. Same survey, same
        69.7 million people. Only the hours rule changes.

        - Counting only people who **did no work at all** gives **17.5%**.
        - Also counting people who **worked 1-19 hours** gives the **33.3%** headline.

        So on NBS's own numbers, **about 16 of the 29 points** between 33.3% and 4.1% come from the
        hours rule alone.

        The other 13 points mix a wider age range (15+ instead of 15-64), farming for one's own
        household being reported separately, a new questionnaire with fieldwork spread across the year,
        and two years of real change. The published figures cannot separate those, so I don't.
        """
    )

st.subheader("What each number counts")
defs = charts.load("mart_metric_definitions").set_index("method_code")
side_by_side = pd.DataFrame(
    {
        "Old NBS method (used until 2020), e.g. 33.3% in Q4 2020": defs.loc["nbs_pre2023_under20h"],
        "New NBS method (used from Q4 2022), e.g. 4.1% in Q1 2023": defs.loc["nbs_icls19"],
    }
).loc[["working_age", "counts_as_employed", "counts_as_unemployed", "labour_force",
       "reference_period", "own_use_food_production", "sample_design", "source_citation"]]
side_by_side.index = ["Working age", "Counts as employed", "Counts as unemployed", "Labour force",
                      "Reference period", "Farming for own household", "Survey design", "Source"]
st.table(side_by_side)

st.markdown(
    "> **Why NBS changed it, in its own words:** the new method was \"informed by the need to produce "
    "comparable labour statistics\" and follows the ILO standard used by Nigeria's neighbours "
    "(NLFS press release, 24 Aug 2023)."
)
st.caption(
    "NBS also notes that the 1-hour rule does not mean an hour of work a week is enough to live on; "
    "living standards are measured by poverty and welfare statistics (NLFS Q2 2023, p26)."
)

with st.expander("Every comparison I make, and whether it crosses definitions"):
    comp = charts.load("mart_rate_comparisons")
    comp = comp.assign(
        **{
            "Rate A": comp.period_a + " " + comp.rate_a.round(1).astype(str) + "% (" + comp.method_a + ")",
            "Rate B": comp.period_b + " " + comp.rate_b.round(1).astype(str) + "% (" + comp.method_b + ")",
            "Difference (pts)": comp.difference_pts.round(1),
            "Crosses definitions?": comp.is_cross_method.map({True: "Yes", False: "No"}),
        }
    )[["Rate A", "Rate B", "Difference (pts)", "Crosses definitions?", "note"]]
    st.dataframe(comp.rename(columns={"note": "Note"}), hide_index=True, use_container_width=True)

with st.expander("All definitions (including ILO series)"):
    st.dataframe(charts.load("mart_metric_definitions").drop(columns=["rate_rows"]), hide_index=True,
                 use_container_width=True)

with st.expander("Chart data"):
    st.dataframe(charts.load("mart_headline_timeline"), hide_index=True, use_container_width=True)

st.subheader("Caveats")
st.markdown(
    """
    - The 17.5% bridge is one quarter only (Q4 2020). It uses the old 15-64 labour force, so it is not the
      same as the 2023 definition. It isolates the hours rule and nothing else.
    - ILO's own processing of the same NBS survey comes out about 1-1.5 points below NBS's headline
      (2022: 3.8% vs 5.3%; 2023: 3.1% vs 4.1%). ILOSTAT files these annual figures under a quarter,
      so the match is approximate. I don't know the reason for the gap and don't guess at one.
    - The ILO modelled estimate (grey) is a statistical model, not a survey. The World Bank's copy and
      ILOSTAT's copy differ for 2021, 2024 and 2025 (different releases of the model).
    - NBS's own documents differ slightly in three places (for example Q3 2023 LU2: 17.3% in the
      highlights, 17.0% in the table). I use the table values and note each one in the data.
    - No NBS figures between Q4 2020 and Q4 2022 are used here.
    """
)

st.caption(
    "Sources: NBS Labour Force Survey reports (Q4 2020; Q4 2022 & Q1 2023 press release; Q2 2023; Q3 2023), "
    "headline figures typed in with page citations. ILOSTAT (CC BY 4.0). World Bank WDI (CC BY 4.0). "
    "Built with Python, DuckDB, dbt, Plotly and Streamlit."
)
