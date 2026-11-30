"""Read tables from the INE JSON API."""

from collections.abc import Iterable

import pandas as pd

from tourism.http import get_json
from tourism.series import Series

BASE_URL = "https://servicios.ine.es/wstempus/js/ES"
COLUMNS = ["month", "series", "value", "provisional"]
DATA_TYPES = {"Definitivo": False, "Provisional": True}


def fetch_table(table: int) -> list:
    # tip=AM adds the names of the period and of the data type to every point.
    return get_json(f"{BASE_URL}/DATOS_TABLA/{table}?tip=AM", timeout=180)


def parse_series(raw: dict, series: Series) -> pd.DataFrame:
    """One row per month. Months without a published figure keep an empty value."""
    # A reused or moved code would silently change what the dashboard shows.
    if series.area not in raw["Nombre"]:
        raise ValueError(f"{series.code} is not about {series.area}: {raw['Nombre']!r}")
    rows = []
    for point in raw["Data"]:
        period = point["T3_Periodo"]
        if not (period.startswith("M") and 1 <= int(period[1:]) <= 12):
            raise ValueError(f"{series.code}: unexpected period {period!r}")
        kind = point["T3_TipoDato"]
        if kind not in DATA_TYPES:
            raise ValueError(f"{series.code}: unknown data type {kind!r}")
        rows.append(
            (f"{point['Anyo']}-{int(period[1:]):02d}", series.key, point["Valor"], DATA_TYPES[kind])
        )
    if not rows:
        raise ValueError(f"{series.code}: no data")
    frame = pd.DataFrame(rows, columns=COLUMNS)
    if frame["month"].duplicated().any():
        raise ValueError(f"{series.code}: repeated months")
    return frame.astype({"value": "float64"})


def parse_table(raw: list, wanted: Iterable[Series]) -> list[pd.DataFrame]:
    by_code = {item["COD"]: item for item in raw}
    frames = []
    for series in wanted:
        if series.code not in by_code:
            raise ValueError(f"{series.code} is missing from table {series.table}")
        frames.append(parse_series(by_code[series.code], series))
    return frames
