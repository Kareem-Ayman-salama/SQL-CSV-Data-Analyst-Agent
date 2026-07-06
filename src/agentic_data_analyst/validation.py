"""Dataset validation utilities."""

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ValidationIssue:
    """A single dataset validation issue.

    Attributes:
        severity: Issue severity label.
        column: Related column name, if applicable.
        message: Human-readable validation message.
    """

    severity: str
    column: str | None
    message: str


def validate_dataframe(dataframe: pd.DataFrame) -> list[ValidationIssue]:
    """Validate basic data quality rules.

    Args:
        dataframe: Dataset to validate.

    Returns:
        list[ValidationIssue]: Validation findings.
    """
    issues: list[ValidationIssue] = []

    if dataframe.empty:
        issues.append(
            ValidationIssue("error", None, "Dataset has no rows."),
        )
        return issues

    duplicate_rows = int(dataframe.duplicated().sum())
    if duplicate_rows > 0:
        issues.append(
            ValidationIssue(
                "warning",
                None,
                f"Dataset contains {duplicate_rows} duplicate rows.",
            ),
        )

    for column in dataframe.columns:
        missing_count = int(dataframe[column].isna().sum())
        if missing_count > 0:
            issues.append(
                ValidationIssue(
                    "warning",
                    str(column),
                    f"Column has {missing_count} missing values.",
                ),
            )

        unique_count = int(dataframe[column].nunique(dropna=True))
        if unique_count == 1:
            issues.append(
                ValidationIssue(
                    "info",
                    str(column),
                    "Column has only one unique non-null value.",
                ),
            )

    return issues
