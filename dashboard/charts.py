"""Plotly figures for the dashboard and the README image.

Colour scheme (validated for colour-blind separation and contrast on the page background):
plum = NBS before 2023, teal = NBS from Q4 2022, ochre = ILO's own processing of the NBS survey,
grey = ILO modelled estimate (context only).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

DATA = Path(__file__).resolve().parent / "data"

SURFACE = "#fbfaf7"
INK = "#1f1d1a"
INK_2 = "#5f5b55"
GRID = "#e8e5df"
AXIS = "#c4c0b8"

PLUM = "#8e3b8a"
TEAL = "#00897b"
OCHRE = "#b7791f"
GREY = "#9a968f"

FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"


def load(name: str) -> pd.DataFrame:
    df = pd.read_csv(DATA / f"{name}.csv")
    if "period_start" in df.columns:
        df["period_start"] = pd.to_datetime(df["period_start"])
    return df


def _base_layout(fig: go.Figure, title: str, subtitle: str, height: int = 560, margin_l: int = 60) -> go.Figure:
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>", x=0, xanchor="left", y=1, yanchor="top", yref="container",
            pad=dict(t=18, l=12), font=dict(size=21, color=INK),
        ),
        font=dict(family=FONT, size=13, color=INK),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        height=height,
        margin=dict(l=margin_l, r=30, t=120, b=110),
        hoverlabel=dict(bgcolor="white", font=dict(family=FONT, color=INK), bordercolor=AXIS),
        legend=dict(orientation="h", x=0.0, y=-0.14, xanchor="left", font=dict(color=INK_2, size=12)),
    )
    # Subtitle as its own line of text: two-line Plotly titles get clipped in exported images.
    fig.add_annotation(text=subtitle, xref="paper", yref="paper", x=0, y=1, yanchor="bottom", xanchor="left",
                       xshift=12 - margin_l, yshift=36, showarrow=False, align="left", font=dict(size=14, color=INK_2))
    return fig


def headline_chart() -> go.Figure:
    """Both rates on one timeline, with the method change marked."""
    df = load("mart_headline_timeline")
    fig = go.Figure()

    def tip(label: str) -> str:
        return (f"<b>{label}</b><br>%{{customdata[0]}}: %{{y:.1f}}%<br>"
                "<span style='font-size:11px'>%{customdata[1]}</span><extra></extra>")

    modelled = df[df.method_code == "ilo_modelled"]
    fig.add_trace(go.Scatter(
        x=modelled.period_start, y=modelled.rate_pct, name="ILO modelled estimate (World Bank)",
        mode="lines", line=dict(color=GREY, width=2),
        customdata=modelled[["period", "source_citation"]], hovertemplate=tip("ILO modelled estimate"),
    ))

    ilo = df[df.method_code == "ilo_microdata_icls19"]
    fig.add_trace(go.Scatter(
        x=ilo.period_start, y=ilo.rate_pct, name="ILO's processing of the NBS survey (new definition)",
        mode="lines+markers", line=dict(color=OCHRE, width=2), marker=dict(size=8, color=OCHRE),
        customdata=ilo[["period", "source_citation"]], hovertemplate=tip("ILO, same survey"),
    ))

    old = df[df.method_code == "nbs_pre2023_under20h"]
    fig.add_trace(go.Scatter(
        x=old.period_start, y=old.rate_pct, name="NBS before 2023 (under 20 hours = unemployed)",
        mode="lines+markers", line=dict(color=PLUM, width=2),
        marker=dict(size=10, color=PLUM, line=dict(color=SURFACE, width=2)),
        customdata=old[["period", "source_citation"]], hovertemplate=tip("NBS, old definition"),
    ))

    zero = df[df.method_code == "nbs_pre2023_zero_hours"]
    fig.add_trace(go.Scatter(
        x=zero.period_start, y=zero.rate_pct, name="NBS, same 2020 survey, 'did no work at all'",
        mode="markers", marker=dict(size=12, symbol="diamond-open", color=PLUM, line=dict(width=2.5)),
        customdata=zero[["period", "source_citation"]], hovertemplate=tip("NBS, international rule on 2020 data"),
    ))

    new = df[df.method_code == "nbs_icls19"]
    fig.add_trace(go.Scatter(
        x=new.period_start, y=new.rate_pct, name="NBS from Q4 2022 (1 hour of work = employed)",
        mode="lines+markers", line=dict(color=TEAL, width=2),
        marker=dict(size=10, color=TEAL, line=dict(color=SURFACE, width=2)),
        customdata=new[["period", "source_citation"]], hovertemplate=tip("NBS, new definition"),
    ))

    change = pd.Timestamp("2022-10-01")
    fig.add_vline(x=change, line=dict(color=INK_2, width=1.5))
    fig.add_annotation(x=change, y=36, text="NBS switches to the ILO definition (Q4 2022)",
                       showarrow=False, xanchor="left", xshift=6, font=dict(color=INK_2, size=12))

    labels = [
        (old.iloc[-1], "33.3%  Q4 2020", -14),
        (zero.iloc[0], "17.5%  same survey, counting<br>only people who did no work", 0),
    ]
    for row, text, yshift in labels:
        fig.add_annotation(x=row.period_start, y=row.rate_pct, text=f"<b>{text}</b>", showarrow=False,
                           xanchor="left", xshift=12, yshift=yshift, align="left", font=dict(color=INK, size=12))
    q1 = new[new.period == "2023Q1"].iloc[0]
    fig.add_annotation(x=q1.period_start, y=q1.rate_pct, text="<b>4.1%  Q1 2023</b>", showarrow=True,
                       arrowhead=0, arrowwidth=1, arrowcolor=INK_2, ax=30, ay=-70, xanchor="left",
                       font=dict(color=INK, size=12))

    fig.update_xaxes(showgrid=False, linecolor=AXIS, ticks="outside", tickcolor=AXIS,
                     tickfont=dict(color=INK_2), range=["2017-10-01", "2025-12-31"], dtick="M12", tickformat="%Y")
    fig.update_yaxes(title=dict(text="Unemployment rate (%)", font=dict(color=INK_2)), range=[0, 40],
                     gridcolor=GRID, zeroline=True, zerolinecolor=AXIS, tickfont=dict(color=INK_2), ticksuffix="%")
    return _base_layout(
        fig,
        "Same country, two unemployment rates",
        "Nigeria, 2018-2025. Each line is a different definition of 'unemployed'. Both NBS figures are correct under their own rules.",
    )


def bridge_chart() -> go.Figure:
    """Q4 2020: one survey, one labour force, three definitions."""
    df = load("mart_q4_2020_bridge").sort_values("display_order")
    labels = [
        "Did no work at all",
        "Did no work, or worked 1-19 hours<br><span style='font-size:11px'>(the published headline)</span>",
        "Did no work, or worked 1-39 hours",
    ]
    fig = go.Figure(go.Bar(
        y=labels, x=df.published_rate_pct, orientation="h",
        marker=dict(color=[PLUM if m == "nbs_pre2023_under20h" else "#c9a3c6" for m in df.method_code],
                    cornerradius=4),
        text=[f"{v:.1f}%" for v in df.published_rate_pct], textposition="outside",
        textfont=dict(color=INK, size=14),
        customdata=df[["persons_counted", "labour_force"]],
        hovertemplate="%{y}<br><b>%{x:.1f}%</b> (%{customdata[0]:,} of %{customdata[1]:,} people)<extra></extra>",
        width=0.55,
    ))
    fig.update_xaxes(range=[0, 66], showgrid=True, gridcolor=GRID, ticksuffix="%", tickfont=dict(color=INK_2),
                     zeroline=True, zerolinecolor=AXIS)
    fig.update_yaxes(autorange="reversed", tickfont=dict(color=INK, size=13), ticklabelstandoff=10)
    fig = _base_layout(
        fig,
        "One quarter, three answers",
        "Q4 2020, same 69.7 million people, three rules NBS published.",
        height=380,
        margin_l=240,
    )
    fig.update_layout(margin=dict(l=240, r=30, t=120, b=40), showlegend=False)
    return fig
