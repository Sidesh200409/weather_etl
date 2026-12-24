from datetime import datetime, timezone

import pipeline
from etl import bronze, sample, silver
from etl.storage import read


def test_bad_values_are_rejected(tmp_path):
    pipeline.run("sample", tmp_path)
    reasons = set(read(tmp_path / "silver_rejected")["reject_reason"].to_pylist())
    assert reasons == {"relative_humidity_2m out of range", "temperature_2m is missing"}


def test_rerun_does_not_duplicate_silver(tmp_path):
    pipeline.run("sample", tmp_path)
    first = read(tmp_path / "silver").num_rows
    pipeline.run("sample", tmp_path)
    table = read(tmp_path / "silver")
    keys = set(zip(table["city"].to_pylist(), table["observed_at"].to_pylist()))
    assert len(keys) == table.num_rows
    assert table.num_rows >= first
    assert read(tmp_path / "bronze").num_rows == 10  # Bronze keeps every run


def test_newer_value_replaces_older(tmp_path):
    now = datetime.now(timezone.utc)
    old = sample.fetch_city("Chennai", now)
    bronze.load(tmp_path, {"Chennai": old}, "sample")
    silver.run(tmp_path)

    hourly_first = old.index('"temperature_2m": [') + len('"temperature_2m": [')
    comma = old.index(",", hourly_first)
    corrected = old[:hourly_first] + "33.3" + old[comma:]
    bronze.load(tmp_path, {"Chennai": corrected}, "sample")
    silver.run(tmp_path)

    rows = sorted(read(tmp_path / "silver").to_pylist(), key=lambda r: r["observed_at"])
    assert rows[0]["temperature_2m"] == 33.3


def test_gold_excludes_forecast_and_flags_partial_days(tmp_path):
    pipeline.run("sample", tmp_path)
    actual_hours = sum(not x for x in read(tmp_path / "silver")["is_forecast"].to_pylist())
    daily = read(tmp_path / "gold_daily_weather").to_pylist()
    assert sum(d["hours_count"] for d in daily) == actual_hours
    assert all(d["is_complete_day"] == (d["hours_count"] == 24) for d in daily)
