# Costa Blanca Tourism

Dashboard of tourism on Spain's Costa Blanca: who comes, how full the hotels are and how it
changes through the year, built in Python from official open data.

**Status:** the dashboard runs locally and the data is refreshed automatically. A live version
comes next.

It shows the year to date against an earlier year, the shape of the season, nights by guests
living in Spain or abroad, and international tourists and spending for the whole region.

- [Plan](docs/PLAN.md)
- [Data notes](docs/DATA.md)
- [Metrics and first findings](docs/METRICS.md)

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
.venv/bin/streamlit run app.py
```

## Data

```bash
PYTHONPATH=src .venv/bin/python -m tourism.ingest
```

Prepared by the author using data extracted from the INE website: www.ine.es
