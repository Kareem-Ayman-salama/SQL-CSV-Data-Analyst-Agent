# Agentic Data Analyst for CSV and SQL Insights

AI-ready data analyst app for CSV files and SQL databases. Users can upload a
CSV, validate data quality, generate profiling insights and charts, ask natural
language questions, run safe read-only SQL, and export a Markdown or PDF report.

## Features

- Upload and inspect CSV datasets
- Validate missing values, duplicates, dtypes, and suspicious columns
- Generate pandas-based profiling summaries
- Create charts from selected columns
- Ask natural language data questions with deterministic local answers
- Execute safe read-only SQL against an in-memory SQLite dataset
- Export Markdown and PDF reports

## Quickstart

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
streamlit run src\\agentic_data_analyst\\app.py
```

## Project Structure

```text
src/agentic_data_analyst/
  app.py              Streamlit presentation layer
  config.py           Environment-based configuration
  data_access.py      CSV loading and SQLite access
  validation.py       Dataset quality checks
  profiling.py        Summary statistics and insights
  charts.py           Chart generation
  nlq.py              Natural language question handling
  reports.py          Markdown and PDF exports
  sql_safety.py       Read-only SQL validation
tests/
  test_sql_safety.py
```
