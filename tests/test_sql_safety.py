"""Tests for SQL safety validation."""

import pytest

from agentic_data_analyst.sql_safety import is_safe_select_query, validate_safe_query


def test_select_query_is_safe() -> None:
    """Allow a single SELECT statement."""
    assert is_safe_select_query("SELECT * FROM dataset LIMIT 5;")


@pytest.mark.parametrize(
    "query",
    [
        "DROP TABLE dataset;",
        "SELECT * FROM dataset; DELETE FROM dataset;",
        "UPDATE dataset SET value = 1;",
        "PRAGMA table_info(dataset);",
    ],
)
def test_write_or_multi_statement_query_is_blocked(query: str) -> None:
    """Block mutating and multi-statement SQL."""
    assert not is_safe_select_query(query)


def test_validate_safe_query_raises_for_unsafe_query() -> None:
    """Raise a clear error for unsafe SQL."""
    with pytest.raises(ValueError, match="Only a single read-only SELECT"):
        validate_safe_query("DELETE FROM dataset;")
