#!/usr/bin/env python3
"""Initialize the database and load data from CSVs.

This script:
1. Creates all tables (via metadata.create_all)
2. Loads CSV data from example_data/ into the database

Run from repo root or use in Dockerfile CMD.
"""
import os
import sys
import asyncio
import logging

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_ROOT = os.path.dirname(SCRIPT_DIR)
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from app.database import engine, metadata
from app.csv_loader import load_all_csvs

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_db():
    """Create tables and load CSV data."""
    logger.info("Creating tables...")
    async with engine.begin() as conn:
        await conn.run_sync(metadata.create_all)
    logger.info("Tables created or already exist")

    # Clear existing data from all tables (delete child tables first)
    logger.info("Clearing existing table data...")
    async with engine.begin() as conn:
        # metadata.sorted_tables gives parent->child order; reverse it to delete children first
        for table in reversed(metadata.sorted_tables):
            logger.info(f"Deleting rows from table {table.name}")
            await conn.execute(table.delete())

    logger.info("Loading CSV data...")
    # example_data directory is at backend root / example_data
    example_data_dir = os.path.join(BACKEND_ROOT, "example_data")
    results = await load_all_csvs(example_data_dir=example_data_dir)
    for filename, rows_loaded in results.items():
        logger.info(f"  {filename}: {rows_loaded} rows")

    logger.info("Database initialization complete")


if __name__ == "__main__":
    asyncio.run(init_db())
