# InsightGenie — AI-Powered Automated Data Analyst

InsightGenie is a web-based **Auto Data Analyst Tool** where users can upload CSV/Excel files and instantly receive:

- Smart data cleaning
- Automated EDA
- Auto-selected visualizations
- Rule-based AI insights
- Downloadable PDF summary report

## Architecture

```text
Streamlit Frontend
      ↓
FastAPI Backend API
      ↓
Python Data Processing Layer (Pandas/NumPy)
      ↓
Insight Engine (correlation, outliers, trend logic)
      ↓
Reports (PDF)
```

## Project Structure

```text
InsightGenie/
├── frontend/
│   └── app.py
├── backend/
│   └── main.py
├── ml_module/
│   ├── preprocessing.py
│   ├── eda.py
│   ├── visualization.py
│   ├── insights.py
│   └── reporting.py
├── tests/
│   └── test_pipeline.py
├── reports/
├── data/
├── requirements.txt
└── README.md
```

## Features Included

### ✅ Smart Data Cleaning
- Removes duplicates
- Handles missing values (median/mode)
- Drops mostly-empty/constant columns
- Generates a **Data Quality Score (0–100)**

### ✅ Automatic EDA
- Shape and column profiling
- Numeric and categorical summaries
- Correlation matrix with strong pair detection

### ✅ Auto Visualization
- Distribution chart (histogram)
- Relationship chart (scatter)
- Correlation heatmap
- Category-based bar chart

### ✅ Outlier Detection
- IQR-based outlier detection
- Outlier count and percentage by numeric column

### ✅ AI Insight Generator
Rule-based narrative insights like:
- Dataset size after cleaning
- Strongest correlation pair
- Most outlier-heavy column
- Simple time-trend insight (when datetime columns exist)

### ✅ Report Export
- Automatically creates `reports/latest_report.pdf`

## Local Setup

### 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Start backend

```bash
uvicorn backend.main:app --reload --port 8000
```

### 3) Start frontend

```bash
streamlit run frontend/app.py
```

## API

### `GET /health`
Returns service status.

### `POST /analyze`
Multipart form:
- `file`: CSV/XLSX/XLS (required)
- `target_column`: optional numeric KPI column

Returns JSON with:
- `cleaning_report`
- `eda`
- `correlation`
- `outliers`
- `insights`
- `charts` (Plotly JSON)
- `report_path`

## Example Workflow

1. Upload `sales_data.csv`
2. System cleans and profiles data
3. Charts and insights are generated
4. User gets analyst-style narrative + PDF report

## Future Enhancements

- Natural language query (“Show sales trend”)
- Dataset chatbot (“Which column has highest variance?”)
- Auto model suggestion (regression/classification)
- Persistent report history with a database
