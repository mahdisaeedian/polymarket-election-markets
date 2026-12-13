# Polymarket markets by country

Builds a simple panel of Polymarket prediction markets about chosen countries. It pages through every market on Polymarket's public API (active and closed), keeps the ones whose question mentions a country and that opened inside a date window, and saves one CSV per country with the question, open and close dates, total volume in USD and the market's condition ID.

## What is in this repository

| Script | What it does | Reads | Writes |
|---|---|---|---|
| `polymarket_markets.py` | Fetches all Polymarket markets (active and closed), keeps those that mention each country and opened inside the date window, and saves one CSV per country. | see script | see script |

`data/` is where you put input files and `output/` is where results go. Neither folder's contents are uploaded to GitHub.

## Requirements

- Python 3.10 or newer
- Install the packages: `pip install -r requirements.txt`

## Input data and where to get it

No account or key is needed; the data comes from Polymarket's public Gamma and CLOB APIs. Set the countries and dates in the last lines of the script:

```python
countries_to_study = ["Iran", "India", "Brazil", "France", "Germany"]
fetch_polymarket_country_panel(countries_to_study, "2025-01-01", "2026-02-12")
```

## How to run

```bash
python polymarket_markets.py        # france_research_data.csv, iran_research_data.csv, ...
```
A log of each run is written to `polymarket_master.log`.

## Sample input and output

The `samples/` folder shows what the files look like:

- `samples/output_france_research_data.csv`: first rows of the France file (real output)

## Notes

- Matching is a plain text search on the question, so it also catches unrelated markets (the sample shows a tennis market about a player called Frances). Filter the CSV before analysis.

## Licence

MIT. See `LICENSE`.
