"""Streamlit UI for InsightGenie."""

from __future__ import annotations

import requests
import streamlit as st
import plotly.io as pio

BACKEND_URL = st.sidebar.text_input("Backend URL", "http://localhost:8000/analyze")

st.title("🧠📊 InsightGenie: Auto Data Analyst")
st.write("Upload a CSV/Excel dataset to get automatic cleaning, charts, and analyst-style insights.")

uploaded = st.file_uploader("Upload dataset", type=["csv", "xlsx", "xls"])
target = st.text_input("Optional target column for KPI insight")

if st.button("Analyze") and uploaded is not None:
    with st.spinner("Analyzing dataset..."):
        files = {"file": (uploaded.name, uploaded.read(), uploaded.type or "application/octet-stream")}
        data = {"target_column": target} if target else {}
        response = requests.post(BACKEND_URL, files=files, data=data, timeout=120)

    if not response.ok:
        st.error(f"Analysis failed: {response.text}")
    else:
        result = response.json()
        st.subheader("Data Quality")
        st.json(result["cleaning_report"])

        st.subheader("AI Insights")
        for insight in result["insights"]:
            st.write(f"- {insight}")

        st.subheader("Outlier Summary")
        st.json(result["outliers"])

        st.subheader("Visualizations")
        charts = result.get("charts", {})
        for title, chart in charts.items():
            st.markdown(f"**{title.replace('_', ' ').title()}**")
            st.plotly_chart(pio.from_json(chart), use_container_width=True)

        st.success(f"PDF report saved at: {result['report_path']}")
