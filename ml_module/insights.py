"""Rule-based insight generation for business users."""

from __future__ import annotations

import pandas as pd


def generate_insights(
    df: pd.DataFrame,
    correlation: dict,
    outliers: dict,
    target_column: str | None = None,
) -> list[str]:
    insights: list[str] = []

    insights.append(f"Dataset contains {df.shape[0]} rows and {df.shape[1]} columns after cleaning.")

    if target_column and target_column in df.columns and pd.api.types.is_numeric_dtype(df[target_column]):
        mean_val = float(df[target_column].mean())
        max_idx = df[target_column].idxmax()
        insights.append(
            f"{target_column} averages {mean_val:.2f}; top record appears at row index {int(max_idx)}."
        )

    strong_pairs = correlation.get("strong_pairs", [])
    if strong_pairs:
        top = max(strong_pairs, key=lambda x: abs(x["correlation"]))
        insights.append(
            "Strong relationship detected between "
            f"{top['column_a']} and {top['column_b']} (r={top['correlation']})."
        )
    else:
        insights.append("No strong linear correlation (|r| ≥ 0.6) was detected between numeric columns.")

    if outliers:
        worst_col = max(outliers.items(), key=lambda kv: kv[1]["count"])
        insights.append(
            f"Outliers are concentrated in {worst_col[0]}: {worst_col[1]['count']} rows ({worst_col[1]['pct']}%)."
        )
    else:
        insights.append("No significant outliers detected by IQR method.")

    trend_line = _infer_trend(df)
    if trend_line:
        insights.append(trend_line)

    return insights


def _infer_trend(df: pd.DataFrame) -> str | None:
    date_columns = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    if not date_columns or not numeric_columns:
        return None

    d_col = date_columns[0]
    n_col = numeric_columns[0]
    ordered = df.sort_values(d_col)
    head_mean = float(ordered[n_col].head(max(1, len(df) // 4)).mean())
    tail_mean = float(ordered[n_col].tail(max(1, len(df) // 4)).mean())
    if tail_mean > head_mean:
        return f"{n_col} shows an upward trend over time based on {d_col}."
    if tail_mean < head_mean:
        return f"{n_col} shows a downward trend over time based on {d_col}."
    return f"{n_col} appears stable over time based on {d_col}."
