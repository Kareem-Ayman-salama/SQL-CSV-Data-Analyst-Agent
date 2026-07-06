"""Chart generation helpers."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure


def get_numeric_columns(dataframe: pd.DataFrame) -> list[str]:
    """Get numeric columns suitable for quantitative charts.

    Args:
        dataframe: Source dataset.

    Returns:
        list[str]: Numeric column names.
    """
    return list(map(str, dataframe.select_dtypes(include="number").columns))


def get_categorical_columns(
    dataframe: pd.DataFrame,
    max_unique_ratio: float = 0.8,
) -> list[str]:
    """Get categorical columns suitable for count and grouped charts.

    Args:
        dataframe: Source dataset.
        max_unique_ratio: Maximum unique ratio for object columns.

    Returns:
        list[str]: Categorical column names.
    """
    categorical_dataframe = dataframe.select_dtypes(
        include=["object", "category", "str"],
    )
    if dataframe.empty:
        return list(map(str, categorical_dataframe.columns))

    return [
        str(column)
        for column in categorical_dataframe.columns
        if dataframe[column].nunique(dropna=True) / len(dataframe) <= max_unique_ratio
    ]


def get_datetime_columns(dataframe: pd.DataFrame) -> list[str]:
    """Infer columns that can be used as datetime axes.

    Args:
        dataframe: Source dataset.

    Returns:
        list[str]: Datetime-like column names.
    """
    datetime_columns: list[str] = []
    for column in dataframe.columns:
        if pd.api.types.is_datetime64_any_dtype(dataframe[column]):
            datetime_columns.append(str(column))
            continue

        if not (
            pd.api.types.is_object_dtype(dataframe[column])
            or pd.api.types.is_string_dtype(dataframe[column])
        ):
            continue

        parsed = pd.to_datetime(dataframe[column], errors="coerce", format="mixed")
        if float(parsed.notna().mean()) >= 0.8:
            datetime_columns.append(str(column))

    return datetime_columns


def create_missingness_figure(dataframe: pd.DataFrame) -> Figure:
    """Create a missing-values bar chart.

    Args:
        dataframe: Source dataset.

    Returns:
        Figure: Matplotlib figure.
    """
    missing_ratio = dataframe.isna().mean().sort_values(ascending=False)
    missing_ratio = missing_ratio[missing_ratio > 0]
    figure, axis = plt.subplots(figsize=(10, 5))

    if missing_ratio.empty:
        axis.text(0.5, 0.5, "No missing values", ha="center", va="center")
        axis.set_axis_off()
        return figure

    sns.barplot(x=missing_ratio.values, y=missing_ratio.index.astype(str), ax=axis)
    axis.set_title("Missing Values by Column")
    axis.set_xlabel("Missing Ratio")
    axis.set_ylabel("Column")
    figure.tight_layout()
    return figure


def create_correlation_figure(dataframe: pd.DataFrame) -> Figure:
    """Create a numeric correlation heatmap.

    Args:
        dataframe: Source dataset.

    Returns:
        Figure: Matplotlib figure.
    """
    numeric_dataframe = dataframe.select_dtypes(include="number")
    figure, axis = plt.subplots(figsize=(10, 7))

    if numeric_dataframe.shape[1] < 2:
        axis.text(
            0.5,
            0.5,
            "At least two numeric columns are required",
            ha="center",
            va="center",
        )
        axis.set_axis_off()
        return figure

    correlation = numeric_dataframe.corr(numeric_only=True)
    sns.heatmap(
        correlation,
        annot=True,
        cmap="vlag",
        center=0,
        fmt=".2f",
        linewidths=0.5,
        ax=axis,
    )
    axis.set_title("Numeric Correlation Heatmap")
    figure.tight_layout()
    return figure


def create_distribution_figure(dataframe: pd.DataFrame, column: str) -> Figure:
    """Create a histogram and boxplot for a numeric column.

    Args:
        dataframe: Source dataset.
        column: Numeric column to plot.

    Returns:
        Figure: Matplotlib figure.
    """
    figure, axes = plt.subplots(1, 2, figsize=(12, 4))
    sns.histplot(dataframe[column].dropna(), kde=True, ax=axes[0])
    sns.boxplot(x=dataframe[column], ax=axes[1])
    axes[0].set_title(f"Distribution of {column}")
    axes[1].set_title(f"Outliers in {column}")
    figure.tight_layout()
    return figure


def create_category_count_figure(
    dataframe: pd.DataFrame,
    column: str,
    top_n: int = 15,
) -> Figure:
    """Create a top-category count chart.

    Args:
        dataframe: Source dataset.
        column: Categorical column to plot.
        top_n: Number of categories to show.

    Returns:
        Figure: Matplotlib figure.
    """
    values = dataframe[column].value_counts(dropna=False).head(top_n)
    figure, axis = plt.subplots(figsize=(10, 5))
    sns.barplot(x=values.values, y=values.index.astype(str), ax=axis)
    axis.set_title(f"Top {top_n} Values in {column}")
    axis.set_xlabel("Count")
    axis.set_ylabel(column)
    figure.tight_layout()
    return figure


def create_scatter_figure(
    dataframe: pd.DataFrame,
    x_column: str,
    y_column: str,
    hue_column: str | None = None,
) -> Figure:
    """Create a scatter chart for numeric relationships.

    Args:
        dataframe: Source dataset.
        x_column: Numeric x-axis column.
        y_column: Numeric y-axis column.
        hue_column: Optional categorical color column.

    Returns:
        Figure: Matplotlib figure.
    """
    figure, axis = plt.subplots(figsize=(9, 6))
    sns.scatterplot(
        data=dataframe,
        x=x_column,
        y=y_column,
        hue=hue_column,
        alpha=0.75,
        ax=axis,
    )
    axis.set_title(f"{y_column} vs {x_column}")
    figure.tight_layout()
    return figure


def create_grouped_boxplot_figure(
    dataframe: pd.DataFrame,
    category_column: str,
    numeric_column: str,
    top_n: int = 10,
) -> Figure:
    """Create a numeric-by-category boxplot.

    Args:
        dataframe: Source dataset.
        category_column: Categorical grouping column.
        numeric_column: Numeric column to compare.
        top_n: Number of top categories to include.

    Returns:
        Figure: Matplotlib figure.
    """
    top_categories = dataframe[category_column].value_counts().head(top_n).index
    filtered = dataframe[dataframe[category_column].isin(top_categories)]
    figure, axis = plt.subplots(figsize=(11, 5))
    sns.boxplot(data=filtered, x=category_column, y=numeric_column, ax=axis)
    axis.set_title(f"{numeric_column} by {category_column}")
    axis.tick_params(axis="x", rotation=30)
    figure.tight_layout()
    return figure


def create_time_series_figure(
    dataframe: pd.DataFrame,
    date_column: str,
    numeric_column: str,
) -> Figure:
    """Create a monthly time-series chart.

    Args:
        dataframe: Source dataset.
        date_column: Datetime-like column.
        numeric_column: Numeric value column.

    Returns:
        Figure: Matplotlib figure.
    """
    working_dataframe = dataframe[[date_column, numeric_column]].copy()
    working_dataframe[date_column] = pd.to_datetime(
        working_dataframe[date_column],
        errors="coerce",
        format="mixed",
    )
    working_dataframe = working_dataframe.dropna(subset=[date_column, numeric_column])
    monthly = (
        working_dataframe.set_index(date_column)[numeric_column]
        .resample("ME")
        .mean()
        .dropna()
    )

    figure, axis = plt.subplots(figsize=(11, 5))
    if monthly.empty:
        axis.text(0.5, 0.5, "No valid time-series data", ha="center", va="center")
        axis.set_axis_off()
        return figure

    monthly.plot(ax=axis)
    axis.set_title(f"Monthly Average {numeric_column} over {date_column}")
    axis.set_xlabel(date_column)
    axis.set_ylabel(numeric_column)
    figure.tight_layout()
    return figure


def create_histogram(
    dataframe: pd.DataFrame,
    column: str,
    output_path: Path,
) -> Path:
    """Create and save a histogram.

    Args:
        dataframe: Source dataset.
        column: Numeric column to plot.
        output_path: Destination image path.

    Returns:
        Path: Saved chart path.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure = create_distribution_figure(dataframe, column)
    figure.savefig(output_path)
    plt.close(figure)
    return output_path


def create_bar_chart(
    dataframe: pd.DataFrame,
    column: str,
    output_path: Path,
    top_n: int = 10,
) -> Path:
    """Create and save a top-category bar chart.

    Args:
        dataframe: Source dataset.
        column: Categorical column to plot.
        output_path: Destination image path.
        top_n: Number of categories to show.

    Returns:
        Path: Saved chart path.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure = create_category_count_figure(dataframe, column, top_n)
    figure.savefig(output_path)
    plt.close(figure)
    return output_path


def close_figure(figure: Figure) -> None:
    """Close a Matplotlib figure after Streamlit renders it.

    Args:
        figure: Figure to close.
    """
    plt.close(figure)
