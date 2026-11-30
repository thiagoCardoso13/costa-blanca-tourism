from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tourism import metrics, summary


def monthly(start, values, name="nights_domestic"):
    index = pd.date_range(start, periods=len(values), freq="MS")
    return pd.DataFrame({name: values}, index=index, dtype="float64")


def with_closure(values_in_closure):
    return monthly("2020-03-01", [10, *values_in_closure, 10])


def test_closure_zeros_and_gaps_are_accepted_and_become_missing():
    values = with_closure([0, np.nan, np.nan])

    metrics.check(values)
    cleaned = metrics.clean(values)

    assert cleaned["nights_domestic"].isna().sum() == 3
    assert values["nights_domestic"].iloc[1] == 0  # the original is not touched


@pytest.mark.parametrize(
    "values, name, message",
    [
        ([1, np.nan, 1], "nights_domestic", "no value"),
        ([1, 0, 1], "nights_domestic", "zero"),
        ([1, -1, 1], "nights_domestic", "negative"),
        ([50, 101, 50], "bed_occupancy", "above 100"),
    ],
)
def test_check_rejects_impossible_figures(values, name, message):
    with pytest.raises(ValueError, match=message):
        metrics.check(monthly("2019-01-01", values, name))


def test_check_allows_a_series_that_starts_later_or_ends_earlier():
    metrics.check(monthly("2019-01-01", [np.nan, 5, 5, np.nan]))


def test_derived_totals_shares_and_stay():
    frame = pd.DataFrame(
        {
            "travellers_domestic": [60.0],
            "travellers_foreign": [40.0],
            "nights_domestic": [150.0],
            "nights_foreign": [250.0],
        }
    )

    out = metrics.add_derived(frame).iloc[0]

    assert out["nights_total"] == 400
    assert out["foreign_share_nights"] == 62.5
    assert out["foreign_share_travellers"] == 40
    assert out["average_stay"] == 4


def test_year_on_year():
    series = monthly("2024-01-01", [100] * 12 + [110] * 12)["nights_domestic"]

    change = metrics.year_on_year(series)

    assert change.iloc[:12].isna().all()
    assert change.iloc[12:].tolist() == pytest.approx([10] * 12)


def test_period_change_only_uses_months_both_years_have():
    # 2025 is complete, 2026 has January and February only.
    values = monthly("2025-01-01", [100, 100] + [900] * 10 + [120, 120])

    assert metrics.period_change(values, "nights_domestic", 2026, 2025) == pytest.approx(20)


def test_rates_cannot_be_summed():
    values = monthly("2025-01-01", [50] * 12 + [53] * 3, "bed_occupancy")

    with pytest.raises(ValueError, match="cannot be summed"):
        metrics.period_change(values, "bed_occupancy", 2026, 2025)
    assert metrics.rate_change(values, "bed_occupancy", 2026, 2025) == pytest.approx(3)


def test_seasonal_profile_skips_pandemic_and_incomplete_years():
    # 2019 = 10, 2020 and 2021 = 999, 2022 = 30, 2023 incomplete.
    values = monthly("2019-01-01", [10] * 12 + [999] * 24 + [30] * 12 + [999] * 3)

    profile = metrics.seasonal_profile(values, "nights_domestic")

    assert profile.index.tolist() == list(range(1, 13))
    assert profile.tolist() == [20] * 12


def test_snapshot_in_the_repository_passes_the_checks():
    values, provisional = metrics.load(Path(__file__).parents[1] / "data/tourism.csv")

    assert values.index.freqstr == "MS"
    assert provisional.shape == values.shape


def test_summary_runs_on_the_repository_snapshot():
    lines = summary.lines(Path(__file__).parents[1] / "data/tourism.csv")

    assert len(lines) == len(summary.SUMS) + len(summary.POINTS) + len(summary.PROFILES)
    assert not any("nan" in line for line in lines)
