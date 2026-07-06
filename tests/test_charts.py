"""Tests for chart column detection."""

import pandas as pd

from agentic_data_analyst.charts import (
    get_categorical_columns,
    get_datetime_columns,
    get_numeric_columns,
)


def test_get_numeric_columns_returns_quantitative_columns() -> None:
    """Return numeric columns only."""
    dataframe = pd.DataFrame(
        {
            "amount": [10.0, 12.5],
            "name": ["A", "B"],
        },
    )

    assert get_numeric_columns(dataframe) == ["amount"]


def test_get_categorical_columns_skips_high_cardinality_text() -> None:
    """Skip object columns that are mostly unique identifiers."""
    dataframe = pd.DataFrame(
        {
            "segment": ["A", "A", "B", "B"],
            "user_id": ["u1", "u2", "u3", "u4"],
        },
    )

    assert get_categorical_columns(dataframe) == ["segment"]


def test_get_datetime_columns_infers_text_dates() -> None:
    """Infer object columns that mostly parse as dates."""
    dataframe = pd.DataFrame(
        {
            "created_at": ["2026-01-01", "2026-01-02", "bad-date", "2026-01-04"],
            "label": ["A", "B", "C", "D"],
        },
    )

    assert get_datetime_columns(dataframe) == []

    dataframe.loc[2, "created_at"] = "2026-01-03"

    assert get_datetime_columns(dataframe) == ["created_at"]
