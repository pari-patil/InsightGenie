"""Rule-based insight generation for tabular datasets."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _top_correlation_sentence(df: pd.DataFrame) -> str | None:
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        return None

    corr = numeric.corr().abs()
    corr_values = corr.where(~np.eye(corr.shape[0], dtype=bool)).stack().sort_values(ascending=False)
    if corr_values.empty:
        return None

    (col_a, col_b), value = corr_values.index[0], corr_values.iloc[0]
    return f"Strongest relationship detected between '{col_a}' and '{col_b}' (|r|={value:.2f})."


def generate_insights(df: pd.DataFrame, outliers: dict[str, int] | None = None) -> list[str]:
    """Create concise analyst-like observations from cleaned data."""
    insights = []
    numeric_cols = list(df.select_dtypes(include="number").columns)

    if numeric_cols:
        highest_mean_col = df[numeric_cols].mean().sort_values(ascending=False).index[0]
        insights.append(
            f"'{highest_mean_col}' has the highest average value ({df[highest_mean_col].mean():.2f}) among numeric columns."
        )

    corr_insight = _top_correlation_sentence(df)
    if corr_insight:
        insights.append(corr_insight)

    if outliers:
        impactful = sorted(outliers.items(), key=lambda item: item[1], reverse=True)
        impactful = [item for item in impactful if item[1] > 0]
        if impactful:
            col, count = impactful[0]
            insights.append(f"Outlier activity is highest in '{col}' with {count} potential outliers (IQR method).")

    if not insights:
        insights.append("Dataset appears balanced with limited numeric signals; consider adding time-series or target fields for richer insights.")

    return insights


def suggest_model_type(df: pd.DataFrame, target_column: str | None = None) -> str:
    """Suggest whether a regression or classification model is likely appropriate."""
    if not target_column or target_column not in df.columns:
        return "Select a target column to get an ML model suggestion."

    target = df[target_column]
    unique_count = target.nunique(dropna=True)

    if pd.api.types.is_numeric_dtype(target) and unique_count > 10:
        return f"Suggested model: Regression (target '{target_column}' is continuous-like)."
    return f"Suggested model: Classification (target '{target_column}' appears categorical/discrete)."
