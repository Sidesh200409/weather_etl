"""Look inside the layers.   python query.py [--source sample]"""
import argparse
from pathlib import Path

import duckdb
from deltalake import DeltaTable

from etl import storage

parser = argparse.ArgumentParser()
parser.add_argument("--source", choices=["api", "sample"], default="api")
data = Path("data") / parser.parse_args().source

con = duckdb.connect()
for name in ["bronze", "silver", "silver_rejected", "gold_daily_weather", "gold_city_summary"]:
    con.register(name, storage.read(data / name))
    count = con.sql(f"SELECT count(*) FROM {name}").fetchall()[0][0]
    print(f"{name:<20} {count} rows")

print("\nGold: city summary")
con.sql("SELECT * FROM gold_city_summary ORDER BY heat_rank").show()

print("Rejected rows by reason")
con.sql("SELECT reject_reason, count(*) AS n FROM silver_rejected GROUP BY ALL ORDER BY n DESC").show()

print("Delta history of the Silver table")
for entry in DeltaTable(str(data / "silver")).history():
    print(f"  version {entry['version']}: {entry['operation']}")

first = storage.read(data / "silver", version=0).num_rows
print(f"Time travel: Silver version 0 had {first} rows")
