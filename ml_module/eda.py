"""Automated exploratory data analysis helpers."""

from __future__ import annotations

import pandas as pd


def dataset_overview(df: pd.DataFrame) -> dict:
    """Return high-level dataset details."""
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "missing_values": int(df.isna().sum().sum()),
    }


def summary_statistics(df: pd.DataFrame) -> dict:
    """Return descriptive statistics for numeric and categorical features."""
    numeric = df.select_dtypes(include="number")
    categorical = df.select_dtypes(exclude="number")

    return {
        "numeric_summary": numeric.describe().round(3).to_dict() if not numeric.empty else {},
        "categorical_summary": categorical.describe().to_dict() if not categorical.empty else {},
    }


def correlation_matrix(df: pd.DataFrame) -> dict:
    """Return Pearson correlation matrix for numeric features."""
    numeric_df = df.select_dtypes(include="number")
    if numeric_df.shape[1] < 2:
        return {}
    return numeric_df.corr(numeric_only=True).round(3).to_dict()


def detect_outliers_iqr(df: pd.DataFrame) -> dict:
    """Detect outliers in numeric columns using the IQR method."""
    outliers = {}
    for column in df.select_dtypes(include="number").columns:
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            outliers[column] = 0
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        count = int(((df[column] < lower_bound) | (df[column] > upper_bound)).sum())
        outliers[column] = count
    return outliers
