"""Exploratory data analysis utilities."""

from __future__ import annotations

import pandas as pd


def summary_stats(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include="number")
    categorical = df.select_dtypes(exclude="number")

    return {
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "columns": [str(c) for c in df.columns],
        "numeric_summary": numeric.describe().round(3).to_dict() if not numeric.empty else {},
        "categorical_summary": {
            col: {
                "unique": int(categorical[col].nunique(dropna=True)),
                "top": None if categorical[col].mode(dropna=True).empty else str(categorical[col].mode(dropna=True).iloc[0]),
            }
            for col in categorical.columns
        },
    }


def correlation_matrix(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        return {"matrix": {}, "strong_pairs": []}

    corr = numeric.corr(numeric_only=True)
    strong_pairs: list[dict[str, object]] = []
    cols = corr.columns.tolist()
    for i, col_a in enumerate(cols):
        for col_b in cols[i + 1 :]:
            value = float(corr.loc[col_a, col_b])
            if abs(value) >= 0.6:
                strong_pairs.append(
                    {"column_a": col_a, "column_b": col_b, "correlation": round(value, 3)}
                )

    return {
        "matrix": corr.round(3).to_dict(),
        "strong_pairs": strong_pairs,
    }


def detect_outliers_iqr(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include="number")
    outlier_report: dict[str, dict[str, float]] = {}

    for col in numeric.columns:
        q1 = numeric[col].quantile(0.25)
        q3 = numeric[col].quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (numeric[col] < lower) | (numeric[col] > upper)
        count = int(mask.sum())
        if count > 0:
            outlier_report[col] = {
                "count": count,
                "pct": round((count / len(df)) * 100, 2),
                "lower_bound": float(lower),
                "upper_bound": float(upper),
            }

    return outlier_report
