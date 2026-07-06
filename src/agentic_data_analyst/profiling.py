"""Pandas-based profiling and insight generation."""

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class DataProfile:
    """Dataset profile summary.

    Attributes:
        rows: Number of rows.
        columns: Number of columns.
        dtypes: Column dtype mapping.
        missing_values: Missing value counts by column.
        numeric_summary: Descriptive stats for numeric columns.
    """

    rows: int
    columns: int
    dtypes: dict[str, str]
    missing_values: dict[str, int]
    numeric_summary: pd.DataFrame


def build_profile(dataframe: pd.DataFrame) -> DataProfile:
    """Build a compact profile for a DataFrame.

    Args:
        dataframe: Dataset to profile.

    Returns:
        DataProfile: Profile summary.
    """
    numeric_dataframe = dataframe.select_dtypes(include="number")
    numeric_summary = (
        numeric_dataframe.describe().transpose()
        if not numeric_dataframe.empty
        else pd.DataFrame()
    )

    return DataProfile(
        rows=int(dataframe.shape[0]),
        columns=int(dataframe.shape[1]),
        dtypes={str(column): str(dtype) for column, dtype in dataframe.dtypes.items()},
        missing_values={
            str(column): int(count) for column, count in dataframe.isna().sum().items()
        },
        numeric_summary=numeric_summary,
    )


def generate_insights(dataframe: pd.DataFrame) -> list[str]:
    """Generate deterministic first-pass data insights.

    Args:
        dataframe: Dataset to analyze.

    Returns:
        list[str]: Human-readable insights.
    """
    insights = [
        "Dataset contains "
        f"{dataframe.shape[0]:,} rows and {dataframe.shape[1]:,} columns."
    ]

    missing_ratio = dataframe.isna().mean().sort_values(ascending=False)
    if not missing_ratio.empty and float(missing_ratio.iloc[0]) > 0:
        column = str(missing_ratio.index[0])
        insights.append(
            f"Highest missingness is in '{column}' at {missing_ratio.iloc[0]:.1%}."
        )

    numeric_dataframe = dataframe.select_dtypes(include="number")
    if not numeric_dataframe.empty:
        variable_columns = numeric_dataframe.std(numeric_only=True).sort_values(
            ascending=False,
        )
        if not variable_columns.empty:
            insights.append(
                f"Most variable numeric column is '{variable_columns.index[0]}'."
            )

    categorical_dataframe = dataframe.select_dtypes(
        include=["object", "category", "str"],
    )
    if not categorical_dataframe.empty:
        column = str(
            categorical_dataframe.nunique().sort_values(ascending=False).index[0],
        )
        insights.append(f"Most diverse categorical column is '{column}'.")

    return insights
