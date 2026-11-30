"""Dashboard of tourism on the Costa Blanca.

Run with: streamlit run app.py
"""

import calendar
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from tourism import metrics, views  # noqa: E402

INK, MUTED = "#0b0b0b", "#9a9993"
RESIDENCE = {"Living in Spain": "#2a78d6", "Living abroad": "#eb6834"}
MONTHS = list(calendar.month_abbr)[1:]
MEASURES = {
    "Overnight stays": ("nights_total", ",.0f"),
    "Nights, living in Spain": ("nights_domestic", ",.0f"),
    "Nights, living abroad": ("nights_foreign", ",.0f"),
    "Bed occupancy (%)": ("bed_occupancy", ".1f"),
    "Foreign share of nights (%)": ("foreign_share_nights", ".1f"),
}


@st.cache_data(ttl=3600)  # the snapshot is replaced by the scheduled update
def load() -> tuple[pd.DataFrame, str, pd.Timestamp | None]:
    values, flags = metrics.load(ROOT / "data" / "tourism.csv")
    info = json.loads((ROOT / "data" / "snapshot.json").read_text(encoding="utf-8"))
    return metrics.add_derived(values), info["retrieved"], views.provisional_since(flags)


def card(column, label: str, data: pd.DataFrame, name: str, other: int, scale=1.0, text="{:,.0f}"):
    figure = views.headline(data, name, other)
    unit = "%" if figure["summed"] else " points"
    column.metric(
        label,
        text.format(figure["value"] * scale),
        f"{figure['change']:+.1f}{unit} vs {other}",
        border=True,
    )


def season_chart(table: pd.DataFrame, years: list[str], title: str, number: str) -> alt.Chart:
    return (
        alt.Chart(table)
        .mark_line(point=alt.OverlayMarkDef(size=60))
        .encode(
            x=alt.X("month:O", sort=MONTHS, scale=alt.Scale(domain=MONTHS), title=None,
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y("value:Q", title=title),
            color=alt.Color("year:N", title=None,
                            legend=alt.Legend(orient="top", symbolType="stroke", symbolSize=400),
                            scale=alt.Scale(domain=years, range=[INK, MUTED])),
            strokeDash=alt.StrokeDash("year:N", legend=None,
                                      scale=alt.Scale(domain=years, range=[[1, 0], [5, 4]])),
            tooltip=[alt.Tooltip("month:O", title="Month"), alt.Tooltip("year:N", title="Year"),
                     alt.Tooltip("value:Q", title=title, format=number)],
        )
        .properties(height=340)
    )


def residence_chart(table: pd.DataFrame) -> alt.Chart:
    return (
        alt.Chart(table)
        .mark_line(strokeWidth=2)
        .encode(
            x=alt.X("month:T", title=None, axis=alt.Axis(format="%Y", tickCount="year")),
            y=alt.Y("value:Q", title="Overnight stays", axis=alt.Axis(format="~s")),
            color=alt.Color("residence:N", title=None, legend=alt.Legend(orient="top"),
                            scale=alt.Scale(domain=list(RESIDENCE),
                                            range=list(RESIDENCE.values()))),
            tooltip=[alt.Tooltip("month:T", title="Month", format="%B %Y"),
                     alt.Tooltip("residence:N", title="Guests"),
                     alt.Tooltip("value:Q", title="Overnight stays", format=",.0f")],
        )
        .properties(height=340)
    )


def region_end(data: pd.DataFrame) -> pd.Timestamp:
    return data["international_tourists"].last_valid_index()


def single_chart(
    data: pd.DataFrame, name: str, title: str, number: str, axis: str = "~s"
) -> alt.Chart:
    table = data.loc["2015-10":region_end(data), name].rename("value")
    table = table.rename_axis("month").reset_index()
    return (
        alt.Chart(table)
        .mark_line(strokeWidth=2, color=INK)
        .encode(
            x=alt.X("month:T", title=None),
            y=alt.Y("value:Q", title=title, axis=alt.Axis(format=axis)),
            tooltip=[alt.Tooltip("month:T", title="Month", format="%B %Y"),
                     alt.Tooltip("value:Q", title=title, format=number)],
        )
        .properties(height=280)
    )


st.set_page_config(page_title="Costa Blanca Tourism", layout="wide")
st.title("Costa Blanca Tourism")
data, retrieved, provisional = load()
latest = data["nights_total"].last_valid_index()
region_latest = data["international_tourists"].last_valid_index()
note = f"Hotel figures up to {latest:%B %Y}. Last change retrieved on {retrieved}."
if provisional is not None:
    note += f" Figures from {provisional:%B %Y} on are provisional."
st.caption(note)

other = st.selectbox(f"Compare {latest.year} with", views.comparison_years(data), width=220)

st.subheader(f"Costa Blanca hotels, {views.period_label(latest)}")
first, second, third, fourth = st.columns(4)
card(first, "Overnight stays", data, "nights_total", other)
card(second, "Nights, living in Spain", data, "nights_domestic", other)
card(third, "Nights, living abroad", data, "nights_foreign", other)
card(fourth, "Average bed occupancy", data, "bed_occupancy", other, text="{:.1f}%")

st.subheader("Through the year")
measure = st.selectbox("Measure", list(MEASURES), width=320)
name, number = MEASURES[measure]
table = views.season(data, name, other)
st.altair_chart(season_chart(table, [str(latest.year), str(other)], measure, number),
                width="stretch")
with st.expander("Table"):
    wide = table.pivot(index="month", columns="year", values="value")
    st.dataframe(wide.reindex([m for m in MONTHS if m in wide.index]))

st.subheader("Who stays: guests living in Spain and abroad")
start, end = st.slider("Years", 1999, latest.year, (2015, latest.year))
residence = views.by_residence(data, start, end)
st.altair_chart(residence_chart(residence), width="stretch")
st.caption("The gap in 2020 is the pandemic closure.")
with st.expander("Table"):
    wide = residence.pivot(index="month", columns="residence", values="value")
    wide.index = wide.index.strftime("%Y-%m")
    st.dataframe(wide)

st.subheader(f"International tourists in the whole Comunitat Valenciana, "
             f"{views.period_label(region_latest)}")
st.info("These figures are for the whole region, not only for the Costa Blanca.")
earlier = views.reference_year(data, "international_tourists", other)
if earlier != other:
    st.caption(f"Region figures only reach {region_latest.year}, so they are compared with "
               f"{earlier}.")
first, second, third = st.columns(3)
card(first, "International tourists", data, "international_tourists", earlier)
card(second, "Their total spending", data, "spend_total", earlier, text="€{:,.0f} M")
spent = views.headline(data, "spend_total", earlier)["value"]
arrived = views.headline(data, "international_tourists", earlier)["value"]
third.metric("Spending per tourist", f"€{spent * 1e6 / arrived:,.0f}", border=True)
left, right = st.columns(2)
left.altair_chart(single_chart(data, "international_tourists", "Tourists per month", ",.0f"),
                  width="stretch")
spending = single_chart(data, "spend_total", "Spending, million euros", ",.0f", axis=",.0f")
right.altair_chart(spending, width="stretch")
st.caption("Spending is in current euros, not adjusted for inflation.")

st.divider()
st.caption(
    "Hotels only: holiday rentals and campsites are not included. Prepared by the author using "
    "data extracted from the INE website: www.ine.es (CC BY 4.0). Not affiliated with or "
    "endorsed by INE."
)
