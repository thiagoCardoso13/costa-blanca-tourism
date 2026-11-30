# Costa Blanca Tourism

Dashboard of tourism on Spain's Costa Blanca: who comes, how full the hotels are and how it
changes through the year, built in Python from official open data.

**Status:** the data is downloaded and the [metrics](docs/METRICS.md) are computed. No charts yet.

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
