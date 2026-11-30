# Costa Blanca tourism dashboard: plan

## Goal

Answer with official data how tourism on the Costa Blanca behaves: season, domestic against
foreign visitors, hotel occupancy and change from year to year. Everything in Python and
everything free.

## Data

INE JSON API. Checked on 2026-11-30 that these tables return the series below.

| Table | Content used | Area |
|---|---|---|
| 2039 | Hotel travellers and overnight stays, residents of Spain and abroad | Costa Blanca |
| 2013 | Open hotels, rooms, bed places and occupancy rates | Costa Blanca |
| 10823 | International tourists | Comunitat Valenciana |
| 10839 | Spending by international tourists | Comunitat Valenciana |

International tourists and spending are only used at region level (Comunitat Valenciana), so
the dashboard must label them as such and not present them as Costa Blanca figures. Hotel
figures cover hotels only, not holiday rentals or campsites.

## Architecture

```
INE API -> ingest (Python) -> checked snapshot in data/ -> metrics -> Streamlit dashboard
                ^
          GitHub Actions (monthly)
```

## Phases

0. Skeleton: package, placeholder dashboard, test, CI.
1. Ingest: download the series, keep a snapshot in the repository, document the data and the
   reuse terms. Done on 2026-11-30: see [data notes](DATA.md).
2. Checks and metrics: gaps, provisional values, year-on-year change, seasonality, foreign
   share. Done on 2026-11-30: see [metrics](METRICS.md).
3. Dashboard: key figures, monthly series, season comparison. Done on 2026-11-30.
4. Monthly refresh with GitHub Actions. Done on 2026-11-30: a weekly run that only commits
   changed figures.
5. Deploy on Streamlit Community Cloud. Done on 2026-11-30 (Python 3.12, no secrets):
   <https://thiagocardoso13-costa-blanca-tourism-app-nobtcf.streamlit.app/>
6. Present: README with findings, demo GIF, portfolio, LinkedIn. Done on 2026-11-30; the
   LinkedIn post is scheduled for 2027-01-19.
