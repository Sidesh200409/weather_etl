"""Run the pipeline: Extract -> Bronze -> Silver -> Gold.

    python pipeline.py                  # real data from Open-Meteo
    python pipeline.py --source sample  # made-up data, no internet needed
"""
import argparse
import logging
from pathlib import Path

from etl import bronze, config, extract, gold, sample, silver

log = logging.getLogger("pipeline")


def run(source: str = "api", data_dir: Path | None = None) -> dict:
    # Separate folders, so sample data can never mix with real data.
    data_dir = Path(data_dir or Path("data") / source)
    data_dir.mkdir(parents=True, exist_ok=True)
    fetch = extract.fetch_city if source == "api" else sample.fetch_city

    log.info("Extracting %d cities from source=%s", len(config.CITIES), source)
    payloads = {city: fetch(city) for city in config.CITIES}

    run_id = bronze.load(data_dir, payloads, source)
    log.info("Bronze: appended %d rows (run %s)", len(payloads), run_id)

    silver_stats = silver.run(data_dir)
    log.info("Silver: %s", silver_stats)

    gold_stats = gold.run(data_dir)
    log.info("Gold: %s", gold_stats)
    return {"silver": silver_stats, "gold": gold_stats}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["api", "sample"], default="api")
    run(parser.parse_args().source)
