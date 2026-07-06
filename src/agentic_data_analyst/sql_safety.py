"""Read-only SQL validation."""

import sqlparse

BLOCKED_KEYWORDS = {
    "ALTER",
    "ATTACH",
    "CREATE",
    "DELETE",
    "DETACH",
    "DROP",
    "INSERT",
    "PRAGMA",
    "REINDEX",
    "REPLACE",
    "TRUNCATE",
    "UPDATE",
    "VACUUM",
}


def is_safe_select_query(query: str) -> bool:
    """Check whether a SQL query is read-only.

    Args:
        query: SQL query submitted by the user.

    Returns:
        bool: True when the query is a single SELECT statement.
    """
    statements = [statement for statement in sqlparse.parse(query) if statement.tokens]
    if len(statements) != 1:
        return False

    statement = statements[0]
    if statement.get_type() != "SELECT":
        return False

    normalized = query.upper()
    return not any(keyword in normalized.split() for keyword in BLOCKED_KEYWORDS)


def validate_safe_query(query: str) -> None:
    """Validate that a query is safe to execute.

    Args:
        query: SQL query submitted by the user.

    Raises:
        ValueError: If the query is not a single read-only SELECT statement.
    """
    if not is_safe_select_query(query):
        raise ValueError("Only a single read-only SELECT query is allowed.")
