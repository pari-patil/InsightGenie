"""Streamlit UI for InsightGenie automated data analysis."""

from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd
import plotly.io as pio
import streamlit as st

from ml_module.pipeline import run_analysis

st.set_page_config(page_title="InsightGenie", layout="wide")
st.title("🧠📊 InsightGenie — Auto Data Analyst")
st.caption("Upload → Clean → Analyze → Visualize → Generate Insights")

uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xls", "xlsx"])

if uploaded_file:
    with NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as temp_file:
        temp_file.write(uploaded_file.getbuffer())
        file_path = Path(temp_file.name)

    df_preview = pd.read_csv(file_path) if file_path.suffix.lower() == ".csv" else pd.read_excel(file_path)
    st.subheader("Dataset Preview")
    st.dataframe(df_preview.head(20), use_container_width=True)

    target_column = st.selectbox("Optional target column for model suggestion", [None, *df_preview.columns])

    if st.button("Run Automated Analysis", type="primary"):
        with st.spinner("Analyzing dataset..."):
            result = run_analysis(file_path, target_column=target_column, report_dir=Path("reports"))

        st.success("Analysis complete!")

        col1, col2, col3 = st.columns(3)
        col1.metric("Rows", result["overview"]["rows"])
        col2.metric("Columns", result["overview"]["columns"])
        col3.metric("Data Quality Score", result["cleaning"]["data_quality_score"])

        st.subheader("Smart Cleaning Summary")
        st.json(result["cleaning"])

        st.subheader("AI-Generated Insights")
        for insight in result["insights"]:
            st.markdown(f"- {insight}")

        st.subheader("Model Suggestion")
        st.info(result["model_suggestion"])

        st.subheader("Outlier Detection (IQR)")
        st.json(result["outliers"])

        st.subheader("Interactive Visualizations")
        for chart in result["charts"]:
            st.markdown(f"**{chart['title']}**")
            st.plotly_chart(pio.from_json(chart["figure"]), use_container_width=True)

        report_path = result.get("report_path")
        if report_path:
            with open(report_path, "rb") as report_file:
                st.download_button(
                    label="Download PDF Report",
                    data=report_file.read(),
                    file_name=Path(report_path).name,
                    mime="application/pdf",
                )

        query = st.text_input("Ask your dataset (example: Which column has highest variance?)")
        if query:
            lower_query = query.lower()
            if "highest variance" in lower_query:
                numeric = df_preview.select_dtypes(include="number")
                if numeric.empty:
                    st.warning("No numeric columns available for variance analysis.")
                else:
                    variance_col = numeric.var().sort_values(ascending=False).index[0]
                    st.write(f"Column with highest variance: **{variance_col}**")
            elif "sales trend" in lower_query:
                numeric = df_preview.select_dtypes(include="number")
                if numeric.empty:
                    st.warning("No numeric columns found for trend chart.")
                else:
                    trend_col = numeric.columns[0]
                    st.line_chart(df_preview[trend_col])
                    st.write(f"Displayed trend for **{trend_col}**.")
            else:
                st.info("Try queries like 'highest variance' or 'sales trend'.")

    file_path.unlink(missing_ok=True)
