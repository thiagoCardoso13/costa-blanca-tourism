# Data notes

Checked on 2026-11-30.

## Source and reuse

[INE JSON API](https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/2039?tip=AM). The
[INE legal notice](https://www.ine.es/dyngs/AYU/en/index.htm?cid=125) applies CC BY 4.0 to its
statistical information unless stated otherwise. For processed data it asks for this citation:

> Prepared by the author using data extracted from the INE website: www.ine.es

The notice also requires the date of the last update when the original includes one, and
forbids suggesting that INE supports the reuse. The API answer used here carries no update
date, so `data/snapshot.json` records the day the figures were retrieved.

## Series

Selected by series code in [`series.py`](../src/tourism/series.py).

| Key | Code | Table | Area | Unit | From |
|---|---|---|---|---|---|
| travellers_domestic | EOT7679 | 2039 | Costa Blanca | travellers | 1999-01 |
| travellers_foreign | EOT7680 | 2039 | Costa Blanca | travellers | 1999-01 |
| nights_domestic | EOT7681 | 2039 | Costa Blanca | overnight stays | 1999-01 |
| nights_foreign | EOT7682 | 2039 | Costa Blanca | overnight stays | 1999-01 |
| open_hotels | EOT558 | 2013 | Costa Blanca | hotels | 1999-01 |
| rooms | EOT24536 | 2013 | Costa Blanca | rooms | 2015-01 |
| bed_places | EOT559 | 2013 | Costa Blanca | bed places | 1999-01 |
| bed_occupancy | EOT560 | 2013 | Costa Blanca | percent | 1999-01 |
| weekend_bed_occupancy | EOT11682 | 2013 | Costa Blanca | percent | 2005-01 |
| room_occupancy | EOT561 | 2013 | Costa Blanca | percent | 1999-01 |
| staff | EOT562 | 2013 | Costa Blanca | people | 1999-01 |
| international_tourists | FREG347 | 10823 | Comunitat Valenciana | people | 2015-10 |
| spend_total | FREG525 | 10839 | Comunitat Valenciana | million EUR | 2015-10 |
| spend_per_tourist | FREG524 | 10839 | Comunitat Valenciana | EUR | 2015-10 |
| spend_per_tourist_day | FREG523 | 10839 | Comunitat Valenciana | EUR | 2015-10 |
| trip_length | FREG801 | 10839 | Comunitat Valenciana | days | 2015-10 |

## Snapshot

`data/tourism.csv` has one row per series and month: `month`, `series`, `value`,
`provisional`.

On 2026-11-30:

- Hotel series (tables 2039 and 2013) reach 2026-10; region series reach 2026-09.
- Values from 2026-01 onwards are marked provisional.
- Hotel series have 0 in 2020-04 and no value in 2020-05 and 2020-06, during the pandemic
  closure. Region series have 0 in 2020-04 and 2020-05. These months must not be read as
  ordinary figures in comparisons.

## Limits

- Hotel figures cover hotels only, not holiday rentals or campsites.
- International tourists and their spending are for the whole Comunitat Valenciana.

## Updating

```bash
PYTHONPATH=src .venv/bin/python -m tourism.ingest
```

The snapshot is rewritten only when a figure changes. Revised values are accepted; the update
stops if a month that was already stored is missing.

The [Update data](../.github/workflows/data.yml) workflow runs this every Monday, tests the new
snapshot and commits it only if figures changed. If a step fails, nothing is committed. The
figures quoted in [METRICS.md](METRICS.md) are those of the date written there and are not
updated automatically.
