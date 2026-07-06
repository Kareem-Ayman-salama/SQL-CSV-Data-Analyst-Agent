"""Application configuration."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration loaded from environment variables.

    Attributes:
        app_name: Display name for the application.
        max_upload_mb: Maximum accepted CSV upload size in megabytes.
        database_url: Database URL used for future production connections.
        report_output_dir: Directory where exported reports are written.
    """

    app_name: str
    max_upload_mb: int
    database_url: str
    report_output_dir: Path


def load_config() -> AppConfig:
    """Load application configuration from environment variables.

    Returns:
        AppConfig: Parsed configuration values.
    """
    load_dotenv()
    return AppConfig(
        app_name=os.getenv(
            "APP_NAME",
            "Agentic Data Analyst for CSV and SQL Insights",
        ),
        max_upload_mb=int(os.getenv("MAX_UPLOAD_MB", "50")),
        database_url=os.getenv("DATABASE_URL", "sqlite:///data/sample.db"),
        report_output_dir=Path(os.getenv("REPORT_OUTPUT_DIR", "reports")),
    )
