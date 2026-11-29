"""Read normalized input tables for preflight and diagnostics."""

from pathlib import Path

import pandas as pd


def read_table(path: Path) -> pd.DataFrame:
    suffix = "" if path.is_dir() else path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix in {".json", ".jsonl", ".ndjson"}:
        return pd.read_json(path, lines=suffix != ".json")
    # Parquet datasets can be directories or files without a standard suffix.
    try:
        return pd.read_parquet(path)
    except ValueError as error:
        if suffix in {"", ".parquet", ".pq"}:
            raise
        raise ValueError(f"unsupported table format for {path}; expected parquet, csv, json, or jsonl") from error
