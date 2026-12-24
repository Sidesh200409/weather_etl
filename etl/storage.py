"""Read a Delta table into Arrow (which DuckDB can query directly)."""
from pathlib import Path

from deltalake import DeltaTable


def read(path: Path, version: int | None = None):
    return DeltaTable(str(path), version=version).to_pyarrow_table(engine="datafusion")
