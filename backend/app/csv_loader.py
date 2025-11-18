"""CSV data loader for populating the database from example_data CSVs."""

import os
import logging
import pandas as pd
from .database import async_session
from . import models

logger = logging.getLogger(__name__)


def _get_example_data_dir() -> str:
    """Return path to example_data directory relative to repo root."""
    base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    return os.path.abspath(os.path.join(base, "example_data"))


def _convert_timestamps(df: pd.DataFrame, column: str = "timestamp") -> pd.DataFrame:
    """Convert a timestamp column to Python datetimes with UTC timezone."""
    if column in df.columns:
        try:
            df[column] = pd.to_datetime(df[column], errors="coerce", utc=True)
        except Exception:
            logger.exception("Failed to parse timestamp column")
    return df


def _sanitize_records(records: list[dict]) -> list[dict]:
    """Sanitize records by converting pandas-specific types to Python-native types."""
    for rec in records:
        for k, v in list(rec.items()):
            # Convert pandas NaT / NA to None
            if pd.isna(v):
                rec[k] = None
                continue

            # Convert pandas.Timestamp to Python datetime
            if hasattr(v, "to_pydatetime"):
                try:
                    rec[k] = v.to_pydatetime()
                except Exception:
                    pass  # Leave as-is if conversion fails
    return records


async def load_csv_to_table(table_name: str, csv_path: str) -> int:
    """Load CSV into a table by name. Return number of rows inserted."""
    try:
        df = pd.read_csv(csv_path)
        if df.empty:
            logger.info(f"CSV {csv_path} is empty, skipping")
            return 0

        # Map CSV to table via models
        table = getattr(models, table_name, None)
        if table is None:
            logger.warning(f"Table '{table_name}' not found in models, skipping {csv_path}")
            return 0

        # Convert timestamps and sanitize records
        df = _convert_timestamps(df)
        records = _sanitize_records(df.to_dict(orient="records"))

        # Insert records into the database
        async with async_session() as session:
            await session.execute(table.insert(), records)
            await session.commit()

        logger.info(f"Loaded {len(records)} rows from {csv_path} into {table_name}")
        return len(records)
    except Exception as e:
        logger.exception(f"Error loading {csv_path}: {e}")
        return 0


async def load_all_csvs(example_data_dir: str = None) -> dict:
    """Auto-load all CSVs from example_data directory.

    Expects CSV names to match table names. Returns a dict of {csv_name: rows_loaded}.
    """
    if not example_data_dir:
        example_data_dir = _get_example_data_dir()

    if not os.path.isdir(example_data_dir):
        logger.warning(f"example_data directory not found at {example_data_dir}")
        return {}

    results = {}
    files = [f for f in os.listdir(example_data_dir) if f.endswith('.csv')]

    # We need to order loading to ensure physicians before messages (messages reference physicians)
    ordered = []
    
    if 'physicians.csv' in files:
        ordered.append('physicians.csv')
        files.remove('physicians.csv')
    
    if 'messages.csv' in files:
        ordered.append('messages.csv')
        files.remove('messages.csv')

    # add remaining files sorted for deterministic order
    ordered.extend(sorted(files))

    for filename in ordered:
        csv_path = os.path.join(example_data_dir, filename)
        table_name = filename[:-4]  # Remove .csv extension
        rows = await load_csv_to_table(table_name, csv_path)
        results[filename] = rows

    return results
