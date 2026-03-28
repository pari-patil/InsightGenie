"""Report export helpers."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF


def export_pdf_report(output_path: str, insights: list[str], quality_score: int) -> str:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "InsightGenie Analysis Report", ln=True)

    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 8, f"Data Quality Score: {quality_score}/100", ln=True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Automated Insights", ln=True)
    pdf.set_font("Helvetica", size=11)

    for idx, insight in enumerate(insights, start=1):
        pdf.multi_cell(0, 7, f"{idx}. {insight}")

    pdf.output(str(path))
    return str(path)
