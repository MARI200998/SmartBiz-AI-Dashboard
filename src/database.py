from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .config import DATABASE_PATH


def initialize_database(data: pd.DataFrame, path: Path = DATABASE_PATH) -> None:
    """Replace the SQLite transaction table with processed data."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        data.to_sql("transactions", connection, if_exists="replace", index=False)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(Date)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_transactions_customer "
            "ON transactions(CustomerID)"
        )


def load_transactions(path: Path = DATABASE_PATH) -> pd.DataFrame:
    """Load transactions from SQLite in read-only mode."""
    if not path.exists():
        raise FileNotFoundError(f"SQLite database does not exist: {path}")
    uri = f"file:{path.resolve().as_posix()}?mode=ro"
    with sqlite3.connect(uri, uri=True) as connection:
        data = pd.read_sql_query("SELECT * FROM transactions", connection)
    if "InvoiceDate" in data:
        data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"])
    if "Date" in data:
        data["Date"] = pd.to_datetime(data["Date"])
    return data


def database_is_ready(path: Path = DATABASE_PATH) -> bool:
    if not path.exists():
        return False
    try:
        uri = f"file:{path.resolve().as_posix()}?mode=ro"
        with sqlite3.connect(uri, uri=True) as connection:
            result = connection.execute(
                "SELECT COUNT(*) FROM sqlite_master "
                "WHERE type='table' AND name='transactions'"
            ).fetchone()
        return bool(result and result[0])
    except sqlite3.Error:
        return False
