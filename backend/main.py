"""FastAPI backend for InsightGenie."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from ml_module.eda import correlation_matrix, detect_outliers_iqr, summary_stats
from ml_module.insights import generate_insights
from ml_module.preprocessing import clean_dataset
from ml_module.reporting import export_pdf_report
from ml_module.visualization import build_visualizations

app = FastAPI(title="InsightGenie API", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/analyze")
async def analyze_dataset(
    file: UploadFile = File(...),
    target_column: str | None = Form(default=None),
) -> dict:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        df = _read_dataframe(file.filename or "uploaded.csv", raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    cleaned_df, cleaning_report = clean_dataset(df)
    eda_summary = summary_stats(cleaned_df)
    corr = correlation_matrix(cleaned_df)
    outliers = detect_outliers_iqr(cleaned_df)
    charts = build_visualizations(cleaned_df)
    insights = generate_insights(cleaned_df, corr, outliers, target_column=target_column)

    report_path = export_pdf_report(
        output_path=str(Path("reports") / "latest_report.pdf"),
        insights=insights,
        quality_score=cleaning_report.quality_score,
    )

    return {
        "cleaning_report": cleaning_report.__dict__,
        "eda": eda_summary,
        "correlation": corr,
        "outliers": outliers,
        "insights": insights,
        "charts": charts,
        "report_path": report_path,
    }


def _read_dataframe(filename: str, payload: bytes) -> pd.DataFrame:
    lowered = filename.lower()
    if lowered.endswith(".csv"):
        return pd.read_csv(BytesIO(payload))
    if lowered.endswith(".xlsx") or lowered.endswith(".xls"):
        return pd.read_excel(BytesIO(payload))
    raise ValueError("Unsupported file type. Please upload CSV or Excel.")
