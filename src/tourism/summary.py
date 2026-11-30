"""Print the headline figures quoted in docs/METRICS.md.

Usage: python -m tourism.summary
"""

from pathlib import Path

from tourism import metrics

SUMS = ("nights_total", "nights_domestic", "nights_foreign", "travellers_total",
        "international_tourists", "spend_total")
POINTS = ("bed_occupancy", "room_occupancy", "foreign_share_nights")
PROFILES = ("nights_total", "bed_occupancy", "foreign_share_nights")


def lines(path: Path = Path("data/tourism.csv"), baseline: int = 2019) -> list[str]:
    values = metrics.add_derived(metrics.load(path)[0])
    out = []
    for column in (*SUMS, *POINTS):
        latest = values[column].last_valid_index()
        year = latest.year
        compare = metrics.period_change if column in SUMS else metrics.rate_change
        unit = "%" if column in SUMS else " points"
        changes = ", ".join(
            f"{compare(values, column, year, other):+.1f}{unit} against {other}"
            for other in (year - 1, baseline)
        )
        out.append(f"{column}, January to {latest:%B %Y}: {changes}")
    for column in PROFILES:
        profile = metrics.seasonal_profile(values, column)
        out.append(
            f"{column}, usual year: highest in month {profile.idxmax()} ({profile.max():,.0f}), "
            f"lowest in month {profile.idxmin()} ({profile.min():,.0f})"
        )
    return out


if __name__ == "__main__":
    print("\n".join(lines()))
