"""Data preprocessing helpers for InsightGenie."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class CleaningReport:
    rows_before: int
    rows_after: int
    duplicates_removed: int
    missing_values_before: int
    missing_values_after: int
    dropped_columns: list[str]
    quality_score: int


def _infer_irrelevant_columns(df: pd.DataFrame) -> list[str]:
    """Drop columns that are mostly empty or constant."""
    dropped: list[str] = []
    for col in df.columns:
        series = df[col]
        null_ratio = float(series.isna().mean())
        nunique = int(series.nunique(dropna=True))
        if null_ratio > 0.8 or nunique <= 1:
            dropped.append(col)
    return dropped


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Apply deterministic preprocessing for analytics."""
    result = df.copy()
    rows_before = len(result)
    missing_before = int(result.isna().sum().sum())

    dropped_columns = _infer_irrelevant_columns(result)
    if dropped_columns:
        result = result.drop(columns=dropped_columns)

    result = result.drop_duplicates()
    duplicates_removed = rows_before - len(result)

    for col in result.columns:
        if pd.api.types.is_numeric_dtype(result[col]):
            result[col] = result[col].fillna(result[col].median())
        else:
            mode = result[col].mode(dropna=True)
            fill_value = mode.iloc[0] if not mode.empty else "Unknown"
            result[col] = result[col].fillna(fill_value)

    for col in result.columns:
        if result[col].dtype == "object":
            parsed = pd.to_datetime(result[col], errors="ignore")
            result[col] = parsed

    missing_after = int(result.isna().sum().sum())
    quality_score = _quality_score(
        rows_before=rows_before,
        rows_after=len(result),
        missing_before=missing_before,
        missing_after=missing_after,
    )

    report = CleaningReport(
        rows_before=rows_before,
        rows_after=len(result),
        duplicates_removed=duplicates_removed,
        missing_values_before=missing_before,
        missing_values_after=missing_after,
        dropped_columns=dropped_columns,
        quality_score=quality_score,
    )
    return result, report


def _quality_score(
    rows_before: int,
    rows_after: int,
    missing_before: int,
    missing_after: int,
) -> int:
    if rows_before == 0:
        return 0
    retention_score = (rows_after / rows_before) * 50
    missing_improvement = 0
    if missing_before > 0:
        missing_improvement = ((missing_before - missing_after) / missing_before) * 50
    else:
        missing_improvement = 50
    score = int(np.clip(round(retention_score + missing_improvement), 0, 100))
    return score
