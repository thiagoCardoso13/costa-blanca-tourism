"""The tables behind each part of the dashboard."""

import calendar

import pandas as pd

from tourism import metrics

# 2020 is not offered: with the closure, only some of its months could be compared.
FIRST_COMPARISON = 2016
LEFT_OUT = (2020,)


def comparison_years(values: pd.DataFrame) -> list[int]:
    """Years the latest year can be compared with, newest first."""
    latest = values["nights_total"].last_valid_index().year
    return [y for y in range(latest - 1, FIRST_COMPARISON - 1, -1) if y not in LEFT_OUT]


def reference_year(values: pd.DataFrame, column: str, chosen: int) -> int:
    """The chosen year, or the year before the series' latest one if that is earlier.

    The region figures arrive after the hotel ones, so early in a year they are still in the
    previous year and must not be compared with themselves.
    """
    return min(chosen, values[column].last_valid_index().year - 1)


def period_label(until: pd.Timestamp) -> str:
    if until.month == 1:
        return f"{until:%B %Y}"
    return f"January to {until:%B %Y}"


def provisional_since(flags: pd.DataFrame) -> pd.Timestamp | None:
    """The first month with a provisional figure in any series."""
    months = flags.index[flags.any(axis=1)]
    return months.min() if len(months) else None


def headline(values: pd.DataFrame, column: str, other: int) -> dict:
    """Year to date figure of the latest year and its change against another year.

    Counts are added up and change in percent. Rates are averaged and change in points.
    """
    latest = values[column].last_valid_index()
    summed = column in (*metrics.COUNTS, "nights_total", "travellers_total")
    both = metrics.same_months(values, column, latest.year, other)
    if summed:
        value = both[latest.year].sum()
        change = metrics.period_change(values, column, latest.year, other)
    else:
        value = both[latest.year].mean()
        change = metrics.rate_change(values, column, latest.year, other)
    return {"value": float(value), "change": change, "summed": summed, "until": latest}


def season(values: pd.DataFrame, column: str, other: int) -> pd.DataFrame:
    """One row per calendar month and year, for the latest year and the other one."""
    latest = values[column].last_valid_index().year
    series = values[column]
    rows = series[series.index.year.isin((latest, other))].dropna()
    return pd.DataFrame(
        {
            "month": [calendar.month_abbr[m] for m in rows.index.month],
            "year": rows.index.year.astype(str),
            "value": rows.to_numpy(),
        }
    )


def by_residence(values: pd.DataFrame, first_year: int, last_year: int) -> pd.DataFrame:
    """Monthly nights by residence. Months without a figure stay empty, to break the line."""
    names = {"nights_domestic": "Living in Spain", "nights_foreign": "Living abroad"}
    part = values.loc[str(first_year) : str(last_year), list(names)]
    part = part.rename(columns=names).rename_axis("month").reset_index()
    return part.melt(id_vars="month", var_name="residence", value_name="value")
