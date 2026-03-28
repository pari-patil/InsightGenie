"""FastAPI backend for automated data analysis."""

from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from ml_module.pipeline import run_analysis

app = FastAPI(title="InsightGenie API", version="0.1.0")


@app.get("/health")
def health_check() -> dict:
    """Service health check endpoint."""
    return {"status": "ok"}


@app.post("/analyze")
async def analyze_dataset(
    file: UploadFile = File(...),
    target_column: str | None = Form(default=None),
) -> dict:
    """Run end-to-end analysis for uploaded dataset file."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".csv", ".xls", ".xlsx"}:
        raise HTTPException(status_code=400, detail="Upload CSV or Excel file.")

    with NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(await file.read())
        temp_path = Path(temp_file.name)

    try:
        return run_analysis(temp_path, target_column=target_column, report_dir=Path("reports"))
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc
    finally:
        temp_path.unlink(missing_ok=True)
