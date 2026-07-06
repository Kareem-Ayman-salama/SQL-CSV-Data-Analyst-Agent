"""Streamlit app for CSV and SQL data analysis."""

from pathlib import Path

import pandas as pd
import streamlit as st

from agentic_data_analyst.charts import (
    close_figure,
    create_category_count_figure,
    create_correlation_figure,
    create_distribution_figure,
    create_grouped_boxplot_figure,
    create_missingness_figure,
    create_scatter_figure,
    create_time_series_figure,
    get_categorical_columns,
    get_datetime_columns,
    get_numeric_columns,
)
from agentic_data_analyst.config import load_config
from agentic_data_analyst.data_access import (
    dataframe_to_sqlite,
    load_csv,
    run_sql_query,
)
from agentic_data_analyst.nlq import answer_question
from agentic_data_analyst.profiling import build_profile, generate_insights
from agentic_data_analyst.reports import (
    build_markdown_report,
    save_markdown_report,
    save_pdf_report,
)
from agentic_data_analyst.sql_safety import validate_safe_query
from agentic_data_analyst.validation import validate_dataframe


def render_profile(dataframe: pd.DataFrame) -> None:
    """Render profile and validation sections.

    Args:
        dataframe: Uploaded dataset.
    """
    profile = build_profile(dataframe)
    insights = generate_insights(dataframe)
    issues = validate_dataframe(dataframe)

    st.subheader("Dataset Summary")
    st.metric("Rows", f"{profile.rows:,}")
    st.metric("Columns", f"{profile.columns:,}")

    st.subheader("Insights")
    for insight in insights:
        st.write(f"- {insight}")

    st.subheader("Validation")
    if issues:
        for issue in issues:
            st.warning(
                f"[{issue.severity}] "
                f"{issue.column or 'dataset'}: {issue.message}",
            )
    else:
        st.success("No validation issues found.")

    st.subheader("Numeric Profile")
    if profile.numeric_summary.empty:
        st.info("No numeric columns found.")
    else:
        st.dataframe(profile.numeric_summary)


def render_charts(dataframe: pd.DataFrame) -> None:
    """Render automatic and interactive charts.

    Args:
        dataframe: Uploaded dataset.
    """
    st.subheader("Visual Explorer")
    numeric_columns = get_numeric_columns(dataframe)
    categorical_columns = get_categorical_columns(dataframe)
    datetime_columns = get_datetime_columns(dataframe)

    overview_tab, distribution_tab, relationship_tab = st.tabs(
        ["Overview", "Distributions", "Relationships"],
    )
    category_tab, time_tab, custom_tab = st.tabs(
        ["Categories", "Time", "Custom"],
    )

    with overview_tab:
        missing_figure = create_missingness_figure(dataframe)
        st.pyplot(missing_figure)
        close_figure(missing_figure)

        correlation_figure = create_correlation_figure(dataframe)
        st.pyplot(correlation_figure)
        close_figure(correlation_figure)

    with distribution_tab:
        if not numeric_columns:
            st.info("No numeric columns available for distribution charts.")
        else:
            selected_numeric_columns = st.multiselect(
                "Numeric columns",
                numeric_columns,
                default=numeric_columns[: min(4, len(numeric_columns))],
            )
            for column in selected_numeric_columns:
                figure = create_distribution_figure(dataframe, column)
                st.pyplot(figure)
                close_figure(figure)

    with relationship_tab:
        if len(numeric_columns) < 2:
            st.info("At least two numeric columns are required.")
        else:
            x_column = st.selectbox("X axis", numeric_columns, key="scatter_x")
            y_options = [column for column in numeric_columns if column != x_column]
            y_column = st.selectbox("Y axis", y_options, key="scatter_y")
            hue_options = ["None", *categorical_columns]
            hue_column = st.selectbox("Color by", hue_options, key="scatter_hue")
            figure = create_scatter_figure(
                dataframe,
                x_column,
                y_column,
                None if hue_column == "None" else hue_column,
            )
            st.pyplot(figure)
            close_figure(figure)

    with category_tab:
        if not categorical_columns:
            st.info("No low-cardinality categorical columns available.")
        else:
            category_column = st.selectbox(
                "Category column",
                categorical_columns,
                key="category_counts",
            )
            figure = create_category_count_figure(dataframe, category_column)
            st.pyplot(figure)
            close_figure(figure)

            if numeric_columns:
                numeric_column = st.selectbox(
                    "Compare numeric column",
                    numeric_columns,
                    key="category_numeric",
                )
                figure = create_grouped_boxplot_figure(
                    dataframe,
                    category_column,
                    numeric_column,
                )
                st.pyplot(figure)
                close_figure(figure)

    with time_tab:
        if not datetime_columns or not numeric_columns:
            st.info("A datetime-like column and a numeric column are required.")
        else:
            date_column = st.selectbox("Date column", datetime_columns)
            numeric_column = st.selectbox("Metric", numeric_columns, key="time_metric")
            figure = create_time_series_figure(dataframe, date_column, numeric_column)
            st.pyplot(figure)
            close_figure(figure)

    with custom_tab:
        chart_type = st.selectbox(
            "Chart type",
            ["Histogram", "Category counts", "Scatter", "Boxplot by category"],
        )
        if chart_type == "Histogram" and numeric_columns:
            column = st.selectbox("Column", numeric_columns, key="custom_hist")
            figure = create_distribution_figure(dataframe, column)
        elif chart_type == "Category counts" and categorical_columns:
            column = st.selectbox("Column", categorical_columns, key="custom_cat")
            figure = create_category_count_figure(dataframe, column)
        elif chart_type == "Scatter" and len(numeric_columns) >= 2:
            x_column = st.selectbox("X column", numeric_columns, key="custom_x")
            y_column = st.selectbox("Y column", numeric_columns, key="custom_y")
            figure = create_scatter_figure(dataframe, x_column, y_column)
        elif (
            chart_type == "Boxplot by category"
            and categorical_columns
            and numeric_columns
        ):
            category_column = st.selectbox(
                "Category",
                categorical_columns,
                key="custom_box_cat",
            )
            numeric_column = st.selectbox(
                "Numeric",
                numeric_columns,
                key="custom_box_num",
            )
            figure = create_grouped_boxplot_figure(
                dataframe,
                category_column,
                numeric_column,
            )
        else:
            st.info("This chart type is not available for the uploaded data.")
            return

        st.pyplot(figure)
        close_figure(figure)


def render_question_answering(dataframe: pd.DataFrame) -> None:
    """Render natural language question answering.

    Args:
        dataframe: Uploaded dataset.
    """
    st.subheader("Ask the Data")
    question = st.text_input(
        "Question",
        placeholder="Which column has the most missing values?",
    )
    if question:
        st.write(answer_question(dataframe, question))


def render_sql(dataframe: pd.DataFrame) -> None:
    """Render safe SQL execution.

    Args:
        dataframe: Uploaded dataset.
    """
    st.subheader("Safe SQL")
    query = st.text_area("SQL query", value="SELECT * FROM dataset LIMIT 10;")
    if st.button("Run SQL"):
        try:
            validate_safe_query(query)
            connection = dataframe_to_sqlite(dataframe)
            result = run_sql_query(connection, query)
            st.dataframe(result)
        except ValueError as error:
            st.error(str(error))


def render_exports(dataframe: pd.DataFrame, report_dir: Path) -> None:
    """Render report export buttons.

    Args:
        dataframe: Uploaded dataset.
        report_dir: Directory for generated reports.
    """
    st.subheader("Export Report")
    profile = build_profile(dataframe)
    insights = generate_insights(dataframe)
    issues = validate_dataframe(dataframe)
    content = build_markdown_report(profile, insights, issues)

    markdown_path = report_dir / "analysis_report.md"
    pdf_path = report_dir / "analysis_report.pdf"

    if st.button("Export Markdown"):
        save_markdown_report(content, markdown_path)
        st.success(f"Saved Markdown report to {markdown_path}")

    if st.button("Export PDF"):
        save_pdf_report(content, pdf_path)
        st.success(f"Saved PDF report to {pdf_path}")


def main() -> None:
    """Run the Streamlit application."""
    config = load_config()
    st.set_page_config(page_title=config.app_name, layout="wide")
    st.title(config.app_name)

    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file is None:
        st.info("Upload a CSV file to start analysis.")
        return

    if uploaded_file.size > config.max_upload_mb * 1024 * 1024:
        st.error(f"File exceeds {config.max_upload_mb} MB upload limit.")
        return

    try:
        dataframe = load_csv(uploaded_file)
    except ValueError as error:
        st.error(str(error))
        return

    st.subheader("Preview")
    st.dataframe(dataframe.head(50))

    render_profile(dataframe)
    render_charts(dataframe)
    render_question_answering(dataframe)
    render_sql(dataframe)
    render_exports(dataframe, config.report_output_dir)


if __name__ == "__main__":
    main()
