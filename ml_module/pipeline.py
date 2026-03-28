"""End-to-end dataset analysis pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from ml_module.eda import correlation_matrix, dataset_overview, detect_outliers_iqr, summary_statistics
from ml_module.insights import generate_insights, suggest_model_type
from ml_module.preprocessing import clean_dataset
from ml_module.reporting import write_pdf_report
from ml_module.visualization import chart_recommendations


def read_uploaded_file(file_path: Path) -> pd.DataFrame:
    """Load CSV or Excel into a DataFrame."""
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file_path)
    if suffix in {".xls", ".xlsx"}:
        return pd.read_excel(file_path)
    raise ValueError("Unsupported file type. Please upload CSV or Excel.")


def run_analysis(file_path: Path, target_column: str | None = None, report_dir: Path | None = None) -> dict:
    """Run full automated analysis and return serializable artifacts."""
    raw_df = read_uploaded_file(file_path)
    cleaning = clean_dataset(raw_df)
    clean_df = cleaning.dataframe

    overview = dataset_overview(clean_df)
    summary = summary_statistics(clean_df)
    correlations = correlation_matrix(clean_df)
    outliers = detect_outliers_iqr(clean_df)
    insights = generate_insights(clean_df, outliers=outliers)
    charts = chart_recommendations(clean_df)
    model_suggestion = suggest_model_type(clean_df, target_column=target_column)

    report_path = None
    if report_dir:
        report_file = report_dir / f"{file_path.stem}_analysis_report.pdf"
        report_path = write_pdf_report(
            output_path=report_file,
            title="Automated Data Analysis Report",
            overview=overview,
            insights=insights,
            outliers=outliers,
        )

    return {
        "cleaning": {
            "dropped_columns": cleaning.dropped_columns,
            "missing_before": cleaning.missing_before,
            "missing_after": cleaning.missing_after,
            "duplicate_rows_removed": cleaning.duplicate_rows_removed,
            "data_quality_score": cleaning.data_quality_score,
        },
        "overview": overview,
        "summary": summary,
        "correlations": correlations,
        "outliers": outliers,
        "insights": insights,
        "charts": charts,
        "model_suggestion": model_suggestion,
        "report_path": str(report_path) if report_path else None,
    }
