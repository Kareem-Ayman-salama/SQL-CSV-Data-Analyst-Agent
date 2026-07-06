"""Natural language question handling for local dataset analysis."""

import re

import pandas as pd


def answer_question(dataframe: pd.DataFrame, question: str) -> str:
    """Answer simple natural language questions deterministically.

    Args:
        dataframe: Dataset used as context.
        question: User question.

    Returns:
        str: Answer generated from local statistics.
    """
    normalized = question.strip().lower()
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)

    if not normalized:
        return "Please ask a data question."

    if "row" in normalized or "record" in normalized:
        return f"The dataset has {dataframe.shape[0]:,} rows."

    if "column" in normalized:
        columns = ", ".join(map(str, dataframe.columns))
        return f"The dataset has {dataframe.shape[1]:,} columns: {columns}."

    if "missing" in normalized or "null" in normalized:
        missing = dataframe.isna().sum().sort_values(ascending=False)
        top_column = str(missing.index[0])
        return f"'{top_column}' has the most missing values: {int(missing.iloc[0]):,}."

    for column in numeric_columns:
        column_name = str(column)
        pattern = re.escape(column_name.lower())
        if re.search(pattern, normalized):
            series = dataframe[column]
            return (
                f"{column_name}: mean={series.mean():.2f}, "
                f"median={series.median():.2f}, min={series.min():.2f}, "
                f"max={series.max():.2f}."
            )

    if numeric_columns:
        return (
            "I can answer summary questions. Try asking about rows, columns, "
            f"missing values, or a numeric column like '{numeric_columns[0]}'."
        )

    return "I can answer row, column, and missing-value questions for this dataset."
