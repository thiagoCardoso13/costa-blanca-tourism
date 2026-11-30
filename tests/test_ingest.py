import json
from datetime import date

import pandas as pd
import pytest

from tourism import ine, ingest
from tourism.series import SERIES

TODAY = date(2026, 11, 30)


def point(year, month, value, kind="Definitivo"):
    return {"Anyo": year, "T3_Periodo": f"M{month:02d}", "Valor": value, "T3_TipoDato": kind}


def raw_series(series, points):
    return {"COD": series.code, "Nombre": f"Total. {series.area}. Dato.", "Data": points}


def fake_fetch(points):
    def fetch(table):
        return [raw_series(s, points) for s in SERIES if s.table == table]

    return fetch


POINTS = [point(2020, 6, None), point(2020, 4, 0.0), point(2026, 1, 12.5, "Provisional")]


def test_parse_keeps_gaps_and_provisional_flag():
    series = SERIES[0]

    frame = ine.parse_series(raw_series(series, POINTS), series)

    assert list(frame["month"]) == ["2020-06", "2020-04", "2026-01"]
    assert pd.isna(frame["value"][0])
    assert frame["value"][1] == 0.0
    assert list(frame["provisional"]) == [False, False, True]


@pytest.mark.parametrize(
    "points, message",
    [
        ([], "no data"),
        ([point(2026, 1, 1), point(2026, 1, 2)], "repeated months"),
        ([point(2026, 1, 1, "Avance")], "unknown data type"),
        ([point(2026, 13, 1)], "unexpected period"),
    ],
)
def test_parse_rejects_bad_data(points, message):
    with pytest.raises(ValueError, match=message):
        ine.parse_series(raw_series(SERIES[0], points), SERIES[0])


def test_parse_rejects_a_series_about_another_area():
    raw = raw_series(SERIES[0], POINTS) | {"Nombre": "Costa del Sol. Dato."}

    with pytest.raises(ValueError, match="is not about Costa Blanca"):
        ine.parse_series(raw, SERIES[0])


def test_parse_table_reports_a_missing_series():
    with pytest.raises(ValueError, match="EOT7679 is missing"):
        ine.parse_table([], [SERIES[0]])


def test_update_writes_the_snapshot_once(tmp_path):
    assert ingest.update(tmp_path, TODAY, fake_fetch(POINTS)) is True
    assert ingest.update(tmp_path, date(2026, 12, 1), fake_fetch(POINTS)) is False

    frame = ingest.read_snapshot(tmp_path / ingest.SNAPSHOT)
    assert len(frame) == len(SERIES) * len(POINTS)
    info = json.loads((tmp_path / ingest.INFO).read_text())
    assert info["retrieved"] == "2026-11-30"
    assert info["last_month"]["travellers_domestic"] == "2026-01"


def test_update_accepts_revised_values(tmp_path):
    ingest.update(tmp_path, TODAY, fake_fetch(POINTS))
    revised = POINTS[:2] + [point(2026, 1, 13.0)]

    assert ingest.update(tmp_path, TODAY, fake_fetch(revised)) is True


def test_update_refuses_to_lose_months(tmp_path):
    ingest.update(tmp_path, TODAY, fake_fetch(POINTS))
    before = (tmp_path / ingest.SNAPSHOT).read_text()

    with pytest.raises(ValueError, match="stored months are missing"):
        ingest.update(tmp_path, TODAY, fake_fetch(POINTS[:2]))

    assert (tmp_path / ingest.SNAPSHOT).read_text() == before
