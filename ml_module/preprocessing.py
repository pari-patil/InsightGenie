"""Data preprocessing utilities for automated analysis."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class CleaningResult:
    """Container for cleaned DataFrame and processing metadata."""

    dataframe: pd.DataFrame
    dropped_columns: list[str]
    missing_before: int
    missing_after: int
    duplicate_rows_removed: int
    data_quality_score: float


def _coerce_numeric_like_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convert columns that look numeric into numeric dtype where possible."""
    coerced = df.copy()
    for column in coerced.select_dtypes(include=["object", "string"]).columns:
        series = coerced[column].astype("string").str.replace(",", "", regex=False)
        converted = pd.to_numeric(series, errors="coerce")
        valid_ratio = converted.notna().mean()
        if valid_ratio >= 0.8:
            coerced[column] = converted
    return coerced


def clean_dataset(df: pd.DataFrame, drop_irrelevant_threshold: float = 0.9) -> CleaningResult:
    """Clean incoming dataset with robust defaults for tabular business data."""
    working_df = df.copy()
    missing_before = int(working_df.isna().sum().sum())

    duplicate_rows_removed = int(working_df.duplicated().sum())
    working_df = working_df.drop_duplicates()

    # Drop mostly-empty columns as irrelevant/noisy fields.
    null_ratio = working_df.isna().mean()
    dropped_columns = [col for col, ratio in null_ratio.items() if ratio >= drop_irrelevant_threshold]
    if dropped_columns:
        working_df = working_df.drop(columns=dropped_columns)

    working_df = _coerce_numeric_like_columns(working_df)

    # Fill missing values by dtype.
    for column in working_df.columns:
        if pd.api.types.is_numeric_dtype(working_df[column]):
            median = working_df[column].median()
            fill_value = float(median) if not np.isnan(median) else 0.0
            working_df[column] = working_df[column].fillna(fill_value)
        elif pd.api.types.is_datetime64_any_dtype(working_df[column]):
            working_df[column] = working_df[column].fillna(method="ffill").fillna(method="bfill")
        else:
            mode = working_df[column].mode(dropna=True)
            fill_value = mode.iloc[0] if not mode.empty else "Unknown"
            working_df[column] = working_df[column].fillna(fill_value)

    missing_after = int(working_df.isna().sum().sum())
    completeness_score = 100.0 * (1 - (missing_after / max(1, working_df.size)))
    duplicate_penalty = min(25.0, duplicate_rows_removed * 0.5)
    drop_penalty = min(15.0, len(dropped_columns) * 1.5)
    data_quality_score = max(0.0, min(100.0, completeness_score - duplicate_penalty - drop_penalty))

    return CleaningResult(
        dataframe=working_df,
        dropped_columns=dropped_columns,
        missing_before=missing_before,
        missing_after=missing_after,
        duplicate_rows_removed=duplicate_rows_removed,
        data_quality_score=round(data_quality_score, 2),
    )
