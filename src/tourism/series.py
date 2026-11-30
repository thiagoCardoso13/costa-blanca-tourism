"""The INE series used by the project, selected by their series code."""

from dataclasses import dataclass

COSTA_BLANCA = "Costa Blanca"
VALENCIA = "Comunitat Valenciana"


@dataclass(frozen=True)
class Series:
    key: str
    code: str
    table: int
    area: str
    unit: str


def _hotel(key: str, code: str, table: int, unit: str) -> Series:
    return Series(key, code, table, COSTA_BLANCA, unit)


def _region(key: str, code: str, table: int, unit: str) -> Series:
    return Series(key, code, table, VALENCIA, unit)


SERIES = (
    _hotel("travellers_domestic", "EOT7679", 2039, "travellers"),
    _hotel("travellers_foreign", "EOT7680", 2039, "travellers"),
    _hotel("nights_domestic", "EOT7681", 2039, "overnight stays"),
    _hotel("nights_foreign", "EOT7682", 2039, "overnight stays"),
    _hotel("open_hotels", "EOT558", 2013, "hotels"),
    _hotel("rooms", "EOT24536", 2013, "rooms"),
    _hotel("bed_places", "EOT559", 2013, "bed places"),
    _hotel("bed_occupancy", "EOT560", 2013, "percent"),
    _hotel("weekend_bed_occupancy", "EOT11682", 2013, "percent"),
    _hotel("room_occupancy", "EOT561", 2013, "percent"),
    _hotel("staff", "EOT562", 2013, "people"),
    _region("international_tourists", "FREG347", 10823, "people"),
    _region("spend_total", "FREG525", 10839, "million EUR"),
    _region("spend_per_tourist", "FREG524", 10839, "EUR"),
    _region("spend_per_tourist_day", "FREG523", 10839, "EUR"),
    _region("trip_length", "FREG801", 10839, "days"),
)
