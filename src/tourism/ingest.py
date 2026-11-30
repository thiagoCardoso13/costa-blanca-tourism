"""Download the INE series and update the snapshot in the repository.

Usage: python -m tourism.ingest [--data data]
"""

import argparse
import json
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pandas as pd

from tourism import ine
from tourism.series import SERIES

SNAPSHOT = "tourism.csv"
INFO = "snapshot.json"


def download(fetch: Callable[[int], list] = ine.fetch_table) -> pd.DataFrame:
    frames = []
    for table in sorted({series.table for series in SERIES}):
        wanted = [series for series in SERIES if series.table == table]
        frames += ine.parse_table(fetch(table), wanted)
        print(f"table {table}: {len(wanted)} series", flush=True)
    data = pd.concat(frames, ignore_index=True)
    return data.sort_values(["series", "month"], ignore_index=True)


def read_snapshot(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"month": str, "series": str, "value": "float64"})


def check_nothing_lost(old: pd.DataFrame, new: pd.DataFrame) -> None:
    """Refuse an update in which a month that was already stored has disappeared.

    INE revises values, which is expected, but a shorter answer means something is wrong.
    """
    keys = ["series", "month"]
    lost = old[keys].merge(new[keys], on=keys, how="left", indicator=True)
    lost = lost[lost["_merge"] == "left_only"]
    if not lost.empty:
        first = lost.iloc[0]
        raise ValueError(
            f"{len(lost)} stored months are missing from the download, "
            f"for example {first['series']} {first['month']}"
        )


def update(
    directory: Path, today: date, fetch: Callable[[int], list] = ine.fetch_table
) -> bool:
    """Write the snapshot if the figures changed. Return whether they did."""
    new = download(fetch)
    path = directory / SNAPSHOT
    text = new.to_csv(index=False, lineterminator="\n")
    if path.exists():
        check_nothing_lost(read_snapshot(path), new)
        if path.read_text(encoding="utf-8") == text:
            return False
    directory.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8", newline="")
    temporary.replace(path)
    last_month = new.dropna(subset=["value"]).groupby("series")["month"].max()
    info = {"retrieved": today.isoformat(), "last_month": last_month.to_dict()}
    (directory / INFO).write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args()
    changed = update(args.data, date.today())
    print("snapshot updated" if changed else "no changes")


if __name__ == "__main__":
    main()
