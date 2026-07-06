"""Data loading and SQL access helpers."""

from __future__ import annotations

import sqlite3
from io import BytesIO
from typing import BinaryIO

import pandas as pd


def load_csv(file: BinaryIO | BytesIO) -> pd.DataFrame:
    """Load a CSV file into a DataFrame.

    Args:
        file: Binary file-like object containing CSV data.

    Returns:
        pd.DataFrame: Parsed dataset.

    Raises:
        ValueError: If the CSV is empty.
    """
    dataframe = pd.read_csv(file)
    if dataframe.empty:
        raise ValueError("Uploaded CSV is empty.")
    return dataframe


def dataframe_to_sqlite(
    dataframe: pd.DataFrame,
    table_name: str = "dataset",
) -> sqlite3.Connection:
    """Create an in-memory SQLite database from a DataFrame.

    Args:
        dataframe: Source dataset.
        table_name: Destination SQLite table name.

    Returns:
        sqlite3.Connection: In-memory connection with the loaded table.
    """
    connection = sqlite3.connect(":memory:")
    dataframe.to_sql(table_name, connection, index=False, if_exists="replace")
    return connection


def run_sql_query(connection: sqlite3.Connection, query: str) -> pd.DataFrame:
    """Run a SQL query and return a DataFrame.

    Args:
        connection: SQLite database connection.
        query: Read-only SQL query.

    Returns:
        pd.DataFrame: Query result.
    """
    return pd.read_sql_query(query, connection)
