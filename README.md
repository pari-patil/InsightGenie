# InsightGenie — AI-Powered Automated Data Analysis

InsightGenie is a web-based auto analyst tool that lets users upload CSV/Excel files and get cleaned data, EDA summaries, visualizations, and AI-style insights in seconds.

## Features

- Smart data cleaning (missing value handling, duplicates removal, dtype conversion).
- Auto EDA (dataset overview, descriptive stats, correlations).
- Interactive visualization suggestions (histogram, scatter, bar chart, heatmap).
- Outlier detection using IQR.
- Rule-based AI insight generation.
- Model suggestion (classification vs regression) based on target column.
- PDF report export.
- Streamlit UI with basic natural language query examples.
- FastAPI backend endpoint for file upload + analysis.

## Project Structure

```text
InsightGenie/
├── app.py                 # Streamlit frontend
├── backend_api.py         # FastAPI backend
├── ml_module/
│   ├── preprocessing.py
│   ├── eda.py
│   ├── visualization.py
│   ├── insights.py
│   ├── reporting.py
│   └── pipeline.py
├── tests/
│   └── test_pipeline.py
├── reports/
├── data/
└── requirements.txt
```

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run Streamlit UI

```bash
streamlit run app.py
```

### Run FastAPI Backend

```bash
uvicorn backend_api:app --reload
```

Then open:

- API docs: `http://127.0.0.1:8000/docs`
- Streamlit UI: `http://localhost:8501`

## Example API Usage

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "file=@data/sales_data.csv" \
  -F "target_column=sales"
```

## Run Tests

```bash
pytest -q
```
