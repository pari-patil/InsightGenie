"""Utilities to generate downloadable analysis reports."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def write_pdf_report(
    output_path: Path,
    title: str,
    overview: dict,
    insights: list[str],
    outliers: dict[str, int],
) -> Path:
    """Create a compact PDF summary report."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report = canvas.Canvas(str(output_path), pagesize=letter)
    width, height = letter
    y = height - 50

    report.setFont("Helvetica-Bold", 14)
    report.drawString(50, y, title)
    y -= 30

    report.setFont("Helvetica", 11)
    report.drawString(50, y, "Dataset Overview")
    y -= 20

    for key, value in overview.items():
        line = f"- {key}: {value}"
        report.drawString(60, y, line[:100])
        y -= 16
        if y < 80:
            report.showPage()
            y = height - 50

    report.drawString(50, y, "Insights")
    y -= 20
    for insight in insights:
        report.drawString(60, y, f"- {insight}"[:110])
        y -= 16
        if y < 80:
            report.showPage()
            y = height - 50

    report.drawString(50, y, "Outlier Summary")
    y -= 20
    for column, count in outliers.items():
        report.drawString(60, y, f"- {column}: {count}")
        y -= 16
        if y < 80:
            report.showPage()
            y = height - 50

    report.save()
    return output_path
