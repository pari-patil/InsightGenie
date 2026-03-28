import pandas as pd

from ml_module.eda import correlation_matrix, detect_outliers_iqr
from ml_module.insights import generate_insights
from ml_module.preprocessing import clean_dataset


def test_clean_dataset_reduces_missing_values():
    df = pd.DataFrame(
        {
            "sales": [100, 120, None, 140],
            "region": ["east", None, "west", "west"],
            "constant": [1, 1, 1, 1],
        }
    )

    cleaned, report = clean_dataset(df)

    assert "constant" not in cleaned.columns
    assert report.missing_values_before > report.missing_values_after
    assert report.quality_score >= 50


def test_generate_insights_returns_correlation_and_outlier_text():
    df = pd.DataFrame(
        {
            "x": [1, 2, 3, 4, 100],
            "y": [2, 4, 6, 8, 200],
        }
    )

    corr = correlation_matrix(df)
    outliers = detect_outliers_iqr(df)
    insights = generate_insights(df, corr, outliers)

    joined = " ".join(insights)
    assert "Strong relationship" in joined
    assert "Outliers" in joined
