# Checks, metrics and first findings

## Checks

[`metrics.py`](../src/tourism/metrics.py) stops if a series has a hole, a zero or a negative
value, or an occupancy rate above 100. The exception is April to June 2020: zeros there are
treated as missing, so the closure never enters a comparison.

## Metrics

- Totals of domestic and foreign travellers and nights, foreign share, average hotel stay
  (nights divided by travellers).
- Change against the same month of an earlier year.
- Year to date: only the months that both years have are compared. Counts are added up.
  Rates are not: the difference is between the averages of the monthly rates, in percentage
  points, which does not weight months by capacity.
- Usual year: the average of each calendar month over the latest five complete years, leaving
  out 2020 and 2021.

## Findings

Snapshot retrieved on 2026-11-30. The 2026 figures are provisional.

Costa Blanca hotels, January to October 2026:

| | against 2025 | against 2019 |
|---|---|---|
| Overnight stays | +2.1% | +6.5% |
| of which residents of Spain | +1.1% | -15.1% |
| of which residents abroad | +2.6% | +26.3% |
| Travellers | +1.3% | +10.8% |
| Bed occupancy | +0.6 points | -1.8 points |
| Foreign share of nights | +0.4 points | +9.4 points |

- Growth since 2019 comes from visitors living abroad. Domestic nights are still below 2019.
- In a usual year August has about three times the overnight stays of January.
- Foreigners are about half of the nights in August and more than six in ten in October.

Comunitat Valenciana (the whole region), January to September 2026:

| | against 2025 | against 2019 |
|---|---|---|
| International tourists | +9.4% | +40.0% |
| Their total spending | +10.0% | +83.3% |

Spending is in current euros: it is not adjusted for inflation, so part of the rise since
2019 is higher prices.

To print these figures again:

```bash
PYTHONPATH=src .venv/bin/python -m tourism.summary
```
