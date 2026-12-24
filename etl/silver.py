"""SILVER: flatten, type, validate, de-duplicate and upsert.

Python flattens the nested JSON; DuckDB SQL applies the rules.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

from . import config, storage

FLAT_SCHEMA = pa.schema([
    ("city", pa.string()),
    ("observed_at", pa.timestamp("us", tz="UTC")),
    ("local_date", pa.date32()),
    ("temperature_2m", pa.float64()),
    ("relative_humidity_2m", pa.float64()),
    ("precipitation", pa.float64()),
    ("wind_speed_10m", pa.float64()),
    ("is_forecast", pa.bool_()),
    ("source", pa.string()),
    ("ingested_at", pa.timestamp("us", tz="UTC")),
    ("run_id", pa.string()),
])


def flatten(bronze_rows: list[dict]) -> pa.Table:
    """Turn parallel arrays inside JSON into one row per city per hour."""
    records = []
    for row in bronze_rows:
        hourly = json.loads(row["payload"])["hourly"]
        zone = ZoneInfo(config.CITIES[row["city"]]["timezone"])
        for i, text in enumerate(hourly["time"]):
            observed = datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
            record = {
                "city": row["city"],
                "observed_at": observed,
                "local_date": observed.astimezone(zone).date(),
                "is_forecast": observed > row["ingested_at"],
                "source": row["source"],
                "ingested_at": row["ingested_at"],
                "run_id": row["run_id"],
            }
            for name in config.HOURLY_VARIABLES:
                record[name] = hourly[name][i]
            records.append(record)
    return pa.Table.from_pylist(records, schema=FLAT_SCHEMA)


def _rejection_rule() -> str:
    """SQL CASE that names the first rule a row breaks (NULL = row is good)."""
    cases = []
    for name, (low, high) in config.VALID_RANGES.items():
        cases.append(f"WHEN {name} IS NULL THEN '{name} is missing'")
        cases.append(f"WHEN {name} NOT BETWEEN {low} AND {high} THEN '{name} out of range'")
    return "CASE " + " ".join(cases) + " END"


def transform(flat: pa.Table) -> tuple[pa.Table, pa.Table]:
    """Return (clean rows, rejected rows)."""
    con = duckdb.connect()
    con.register("flat", flat)
    con.execute(f"CREATE TABLE checked AS SELECT *, {_rejection_rule()} AS reject_reason FROM flat")
    # Keep only the newest good version of each (city, hour).
    good = con.sql("""
        SELECT * EXCLUDE (reject_reason)
        FROM checked
        WHERE reject_reason IS NULL
        QUALIFY row_number() OVER (
            PARTITION BY city, observed_at ORDER BY ingested_at DESC
        ) = 1
        ORDER BY city, observed_at
    """).to_arrow_table()
    bad = con.sql("""
        SELECT * FROM checked
        WHERE reject_reason IS NOT NULL
        ORDER BY city, observed_at, ingested_at
    """).to_arrow_table()
    con.close()
    return good, bad


def upsert(path: Path, table: pa.Table) -> dict:
    """MERGE: update changed hours, insert new hours, leave the rest alone."""
    if not DeltaTable.is_deltatable(str(path)):
        write_deltalake(str(path), table)
        return {"num_target_rows_inserted": table.num_rows, "num_target_rows_updated": 0}
    # Rewrite a row only if it is newer AND something actually differs.
    compared = config.HOURLY_VARIABLES + ["is_forecast"]
    changed = " OR ".join(f"(t.{c} IS DISTINCT FROM s.{c})" for c in compared)
    return (
        DeltaTable(str(path))
        .merge(
            source=table,
            predicate="t.city = s.city AND t.observed_at = s.observed_at",
            source_alias="s",
            target_alias="t",
        )
        .when_matched_update_all(predicate=f"s.ingested_at > t.ingested_at AND ({changed})")
        .when_not_matched_insert_all()
        .execute()
    )


def run(data_dir: Path) -> dict:
    bronze = storage.read(data_dir / "bronze").to_pylist()
    good, bad = transform(flatten(bronze))
    metrics = upsert(data_dir / "silver", good)
    write_deltalake(str(data_dir / "silver_rejected"), bad, mode="overwrite")
    return {
        "inserted": metrics["num_target_rows_inserted"],
        "updated": metrics["num_target_rows_updated"],
        "rejected": bad.num_rows,
    }
