"""Check the snapshot and compute the figures shown by the dashboard.

Tables here have one row per month (a DatetimeIndex) and one column per series.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from tourism.ingest import read_snapshot

# Months of the 2020 closure. INE gives zero or nothing for them.
CLOSURE = pd.date_range("2020-04-01", "2020-06-01", freq="MS")
# Years left out of the usual seasonal shape.
PANDEMIC_YEARS = (2020, 2021)

COUNTS = (
    "travellers_domestic",
    "travellers_foreign",
    "nights_domestic",
    "nights_foreign",
    "international_tourists",
    "spend_total",
)
RATES = ("bed_occupancy", "weekend_bed_occupancy", "room_occupancy")


def load(path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the checked values and the provisional flags."""
    data = read_snapshot(path)
    data["month"] = pd.to_datetime(data["month"], format="%Y-%m")
    values = data.pivot(index="month", columns="series", values="value").asfreq("MS")
    flags = data.pivot(index="month", columns="series", values="provisional").asfreq("MS")
    provisional = flags.eq(True)
    check(values)
    return clean(values), provisional


def check(values: pd.DataFrame) -> None:
    """Fail on figures that cannot be right."""
    for name in values.columns:
        series = values[name]
        published = series.loc[series.first_valid_index() : series.last_valid_index()]
        holes = published[published.isna()].index.difference(CLOSURE)
        if len(holes):
            raise ValueError(f"{name}: no value for {holes[0]:%Y-%m}")
        if (series < 0).any():
            raise ValueError(f"{name}: negative value")
        zeros = series[series == 0].index.difference(CLOSURE)
        if len(zeros):
            raise ValueError(f"{name}: zero in {zeros[0]:%Y-%m}")
        if name in RATES and (series > 100).any():
            raise ValueError(f"{name}: above 100 percent")


def clean(values: pd.DataFrame) -> pd.DataFrame:
    """Treat the zeros of the closure as missing, so they never enter a comparison."""
    cleaned = values.copy()
    closed = cleaned.index.isin(CLOSURE)
    cleaned.loc[closed] = cleaned.loc[closed].replace(0, np.nan)
    return cleaned


def add_derived(values: pd.DataFrame) -> pd.DataFrame:
    """Add totals, foreign shares and the average hotel stay."""
    out = values.copy()
    for kind in ("travellers", "nights"):
        total = out[f"{kind}_domestic"] + out[f"{kind}_foreign"]
        out[f"{kind}_total"] = total
        out[f"foreign_share_{kind}"] = 100 * out[f"{kind}_foreign"] / total
    out["average_stay"] = out["nights_total"] / out["travellers_total"]
    return out


def year_on_year(series: pd.Series, years: int = 1) -> pd.Series:
    """Percent change against the same month some years before."""
    return 100 * (series / series.shift(12 * years) - 1)


def same_months(values: pd.DataFrame, column: str, year: int, other: int) -> pd.DataFrame:
    """The months for which both years have a figure, one column per year."""
    series = values[column].dropna()
    pair = {y: series[series.index.year == y] for y in (year, other)}
    for y, part in pair.items():
        pair[y] = part.set_axis(part.index.month)
    return pd.DataFrame(pair).dropna()


def period_change(values: pd.DataFrame, column: str, year: int, other: int) -> float:
    """Percent change between two years over the months both have.

    For counts. Rates must not be added up, see rate_change.
    """
    if column not in (*COUNTS, "travellers_total", "nights_total"):
        raise ValueError(f"{column} cannot be summed")
    both = same_months(values, column, year, other)
    if both.empty:
        return float("nan")
    return float(100 * (both[year].sum() / both[other].sum() - 1))


def rate_change(values: pd.DataFrame, column: str, year: int, other: int) -> float:
    """Difference in percentage points between the averages of the monthly rates."""
    both = same_months(values, column, year, other)
    return float(both[year].mean() - both[other].mean())


def seasonal_profile(values: pd.DataFrame, column: str, years: int = 5) -> pd.Series:
    """Average of each calendar month over the latest complete years outside the pandemic."""
    series = values[column]
    counts = series.groupby(series.index.year).count()
    complete = [y for y, n in counts.items() if n == 12 and y not in PANDEMIC_YEARS]
    if not complete:
        raise ValueError(f"{column}: no complete year")
    chosen = series[series.index.year.isin(complete[-years:])]
    return chosen.groupby(chosen.index.month).mean()
