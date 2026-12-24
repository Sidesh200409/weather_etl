# Weather ETL: Open-Meteo -> Bronze / Silver / Gold (Delta Lake + DuckDB)

## Run it (Python 3.11 or newer)

    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python pipeline.py                 # real data
    python query.py
    pytest

No internet: add `--source sample` to `pipeline.py` and `query.py`.
Sample data is made up and is stored in `data/sample`, real data in `data/api`.

## Layout

    pipeline.py        runs the steps in order
    query.py           shows results, history and time travel
    etl/config.py      cities, variables, quality rules
    etl/extract.py     API call with retries
    etl/sample.py      made-up offline data
    etl/bronze.py      raw append
    etl/silver.py      flatten, validate, de-duplicate, MERGE
    etl/gold.py        SQL aggregates
    etl/storage.py     read Delta into Arrow

Weather data: Open-Meteo (https://open-meteo.com/), CC BY 4.0.
The free API is for non-commercial use.
