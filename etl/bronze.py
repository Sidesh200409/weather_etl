"""BRONZE: append the untouched API response plus metadata. Never edit it."""
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
from deltalake import write_deltalake

SCHEMA = pa.schema([
    ("run_id", pa.string()),
    ("ingested_at", pa.timestamp("us", tz="UTC")),
    ("ingest_date", pa.string()),
    ("source", pa.string()),
    ("city", pa.string()),
    ("payload", pa.string()),
])


def load(data_dir: Path, payloads: dict[str, str], source: str) -> str:
    """Write one row per city. Returns the id of this run."""
    run_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    rows = [
        {"run_id": run_id, "ingested_at": now, "ingest_date": now.date().isoformat(),
         "source": source, "city": city, "payload": payload}
        for city, payload in payloads.items()
    ]
    write_deltalake(
        str(data_dir / "bronze"),
        pa.Table.from_pylist(rows, schema=SCHEMA),
        mode="append",
        partition_by=["ingest_date"],
    )
    return run_id
