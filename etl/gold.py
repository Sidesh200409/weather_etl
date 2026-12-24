"""GOLD: business-ready aggregates, written in SQL and rebuilt every run."""
from pathlib import Path

import duckdb
from deltalake import write_deltalake

from . import storage

DAILY_SQL = """
SELECT
    city,
    local_date,
    round(min(temperature_2m), 1)       AS min_temp_c,
    round(avg(temperature_2m), 1)       AS avg_temp_c,
    round(max(temperature_2m), 1)       AS max_temp_c,
    round(avg(relative_humidity_2m), 1) AS avg_humidity_pct,
    round(sum(precipitation), 1)        AS total_rain_mm,
    round(max(wind_speed_10m), 1)       AS max_wind_kmh,
    count(*)                            AS hours_count,
    count(*) = 24                       AS is_complete_day
FROM silver
WHERE NOT is_forecast
GROUP BY city, local_date
ORDER BY city, local_date
"""

# Uses only complete days so that a half-finished day cannot skew the ranking.
SUMMARY_SQL = """
SELECT
    city,
    count(*)                                      AS complete_days,
    min(local_date)                               AS from_date,
    max(local_date)                               AS to_date,
    round(avg(avg_temp_c), 1)                     AS avg_temp_c,
    max(max_temp_c)                               AS highest_temp_c,
    round(sum(total_rain_mm), 1)                  AS total_rain_mm,
    rank() OVER (ORDER BY avg(avg_temp_c) DESC)   AS heat_rank
FROM daily
WHERE is_complete_day
GROUP BY city
ORDER BY heat_rank, city
"""


def run(data_dir: Path) -> dict:
    con = duckdb.connect()
    con.register("silver", storage.read(data_dir / "silver"))
    daily = con.sql(DAILY_SQL).to_arrow_table()
    con.register("daily", daily)
    summary = con.sql(SUMMARY_SQL).to_arrow_table()
    con.close()
    write_deltalake(str(data_dir / "gold_daily_weather"), daily, mode="overwrite")
    write_deltalake(str(data_dir / "gold_city_summary"), summary, mode="overwrite")
    return {"daily_rows": daily.num_rows, "summary_rows": summary.num_rows}
