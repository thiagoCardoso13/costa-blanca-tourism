# Costa Blanca Tourism

Who stays in the hotels of Spain's Costa Blanca, and how has that changed? A dashboard built in
Python from official open data, refreshed automatically.

**Live dashboard:** <https://thiagocardoso13-costa-blanca-tourism-app-nobtcf.streamlit.app/>
(free hosting: if it is asleep, it takes a while to wake up).

![Comparing years, the season month by month, guests by residence and the region figures](docs/demo.gif)

## What the data says

Hotels on the Costa Blanca, January to October 2026 (provisional figures, retrieved on
2026-11-30):

| | against 2025 | against 2019 |
|---|---|---|
| Overnight stays | +2.1% | +6.5% |
| by guests living in Spain | +1.1% | -15.1% |
| by guests living abroad | +2.6% | +26.3% |

- The growth since 2019 comes from guests living abroad. Nights by residents of Spain are
  still below 2019.
- In a usual year August has about three times the overnight stays of January.

These figures cover hotels only, not holiday rentals or campsites. More in
[metrics and findings](docs/METRICS.md).

## How it works

```
INE API -> ingest -> snapshot in data/ -> checks and metrics -> Streamlit dashboard
             ^
      GitHub Actions, every Monday
```

- The snapshot is rewritten only when a figure changes, and an update that would lose stored
  months is refused.
- Impossible values stop the pipeline, and the zeros of the 2020 closure never enter a
  comparison.
- Only months that both years have are compared, and occupancy rates are never added up.

Python, pandas, Streamlit, Altair, pytest and GitHub Actions.

## Run it

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
.venv/bin/streamlit run app.py
```

To download the figures again:

```bash
PYTHONPATH=src .venv/bin/python -m tourism.ingest
```

## Documentation

- [Data notes](docs/DATA.md): series, reuse terms and limits
- [Metrics and findings](docs/METRICS.md)
- [Plan](docs/PLAN.md)

## Data and licence

Prepared by the author using data extracted from the INE website: www.ine.es (CC BY 4.0). Not
affiliated with or endorsed by INE. The code is under the [MIT licence](LICENSE).
