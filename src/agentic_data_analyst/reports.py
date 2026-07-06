"""Report export utilities."""

from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from agentic_data_analyst.profiling import DataProfile
from agentic_data_analyst.validation import ValidationIssue


def build_markdown_report(
    profile: DataProfile,
    insights: list[str],
    issues: list[ValidationIssue],
) -> str:
    """Build a Markdown analysis report.

    Args:
        profile: Dataset profile.
        insights: Generated insight lines.
        issues: Validation issues.

    Returns:
        str: Markdown report content.
    """
    lines = [
        "# Agentic Data Analyst Report",
        "",
        "## Dataset Summary",
        f"- Rows: {profile.rows:,}",
        f"- Columns: {profile.columns:,}",
        "",
        "## Insights",
    ]
    lines.extend(f"- {insight}" for insight in insights)
    lines.extend(["", "## Validation"])

    if issues:
        lines.extend(
            f"- [{issue.severity}] {issue.column or 'dataset'}: {issue.message}"
            for issue in issues
        )
    else:
        lines.append("- No validation issues found.")

    return "\n".join(lines)


def save_markdown_report(content: str, output_path: Path) -> Path:
    """Save a Markdown report.

    Args:
        content: Markdown content.
        output_path: Destination path.

    Returns:
        Path: Saved report path.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def save_pdf_report(content: str, output_path: Path) -> Path:
    """Save a simple PDF report from Markdown-like content.

    Args:
        content: Report content.
        output_path: Destination PDF path.

    Returns:
        Path: Saved PDF path.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(output_path), pagesize=letter)
    _, page_height = letter
    y_position = page_height - 48

    for line in content.splitlines():
        if y_position < 48:
            pdf.showPage()
            y_position = page_height - 48
        pdf.drawString(48, y_position, line[:110])
        y_position -= 16

    pdf.save()
    return output_path
