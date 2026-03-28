"""Chart generation utilities using Plotly for interactive dashboards."""

from __future__ import annotations

import pandas as pd
import plotly.express as px


def chart_recommendations(df: pd.DataFrame, max_charts: int = 4) -> list[dict]:
    """Auto-select charts based on detected data types."""
    charts = []
    numeric_cols = list(df.select_dtypes(include="number").columns)
    categorical_cols = list(df.select_dtypes(exclude="number").columns)

    if numeric_cols:
        charts.append(
            {
                "title": f"Distribution of {numeric_cols[0]}",
                "figure": px.histogram(df, x=numeric_cols[0], nbins=30).to_json(),
                "type": "histogram",
            }
        )

    if len(numeric_cols) >= 2:
        charts.append(
            {
                "title": f"{numeric_cols[0]} vs {numeric_cols[1]}",
                "figure": px.scatter(df, x=numeric_cols[0], y=numeric_cols[1]).to_json(),
                "type": "scatter",
            }
        )

    if categorical_cols and numeric_cols:
        grouped = (
            df.groupby(categorical_cols[0], dropna=False)[numeric_cols[0]]
            .mean()
            .reset_index()
            .sort_values(by=numeric_cols[0], ascending=False)
            .head(10)
        )
        charts.append(
            {
                "title": f"Average {numeric_cols[0]} by {categorical_cols[0]}",
                "figure": px.bar(grouped, x=categorical_cols[0], y=numeric_cols[0]).to_json(),
                "type": "bar",
            }
        )

    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr().round(3)
        charts.append(
            {
                "title": "Correlation Heatmap",
                "figure": px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r").to_json(),
                "type": "heatmap",
            }
        )

    return charts[:max_charts]
