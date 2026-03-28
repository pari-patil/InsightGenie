"""Automatic visualization selection and generation."""

from __future__ import annotations

import pandas as pd
import plotly.express as px


def build_visualizations(df: pd.DataFrame) -> dict:
    """Return chart specs serialized to Plotly JSON."""
    charts: dict[str, dict] = {}

    numeric = df.select_dtypes(include="number")
    categorical = df.select_dtypes(exclude="number")

    if not numeric.empty:
        first_num = numeric.columns[0]
        hist = px.histogram(df, x=first_num, title=f"Distribution of {first_num}")
        charts["distribution"] = hist.to_json()

    if len(numeric.columns) >= 2:
        x_col, y_col = numeric.columns[:2]
        scatter = px.scatter(df, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
        charts["relationship"] = scatter.to_json()

        corr = numeric.corr(numeric_only=True)
        heatmap = px.imshow(corr, text_auto=True, title="Correlation Heatmap")
        charts["correlation"] = heatmap.to_json()

    if not categorical.empty and not numeric.empty:
        cat_col = categorical.columns[0]
        num_col = numeric.columns[0]
        grouped = (
            df.groupby(cat_col, as_index=False)[num_col]
            .mean(numeric_only=True)
            .sort_values(num_col, ascending=False)
            .head(10)
        )
        bar = px.bar(grouped, x=cat_col, y=num_col, title=f"Average {num_col} by {cat_col}")
        charts["category_bar"] = bar.to_json()

    return charts
