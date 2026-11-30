import numpy as np
import pandas as pd
import pytest

from tourism import views


def frame(start="2018-01-01", periods=24, **columns):
    index = pd.date_range(start, periods=periods, freq="MS")
    return pd.DataFrame(columns, index=index, dtype="float64")


def test_comparison_years_are_newest_first_without_2020():
    data = frame("2024-01-01", 30, nights_total=np.ones(30))

    assert views.comparison_years(data)[:2] == [2025, 2024]
    assert 2020 not in views.comparison_years(data)
    assert views.comparison_years(data)[-1] == 2016


def test_headline_sums_counts_over_the_shared_months():
    data = frame(periods=14, nights_total=[100] * 12 + [110, 110])

    figure = views.headline(data, "nights_total", 2018)

    assert figure["value"] == 220
    assert figure["change"] == pytest.approx(10)
    assert figure["summed"] is True


def test_headline_averages_rates_and_reports_points():
    data = frame(periods=14, bed_occupancy=[50] * 12 + [60, 62])

    figure = views.headline(data, "bed_occupancy", 2018)

    assert figure["value"] == 61
    assert figure["change"] == 11
    assert figure["summed"] is False


def test_season_has_one_row_per_month_of_both_years():
    data = frame(periods=14, nights_total=range(14))

    table = views.season(data, "nights_total", 2018)

    assert table.groupby("year").size().to_dict() == {"2018": 12, "2019": 2}
    assert table["month"].iloc[0] == "Jan"


def test_by_residence_keeps_empty_months():
    data = frame(periods=3, nights_domestic=[1, np.nan, 3], nights_foreign=[4, np.nan, 6])

    table = views.by_residence(data, 2018, 2018)

    assert len(table) == 6
    assert table["value"].isna().sum() == 2
