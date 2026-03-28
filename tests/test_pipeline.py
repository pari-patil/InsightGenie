from pathlib import Path

import pandas as pd

from ml_module.pipeline import run_analysis


def test_run_analysis_end_to_end(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.csv"
    pd.DataFrame(
        {
            "sales": [10, 20, 20, 40, None],
            "profit": [1, 4, 4, 7, 10],
            "category": ["A", "B", "B", "A", None],
        }
    ).to_csv(file_path, index=False)

    result = run_analysis(file_path, target_column="sales", report_dir=tmp_path)

    assert "insights" in result
    assert result["overview"]["rows"] == 5
    assert result["cleaning"]["missing_after"] == 0
    assert result["model_suggestion"].startswith("Suggested model")
    assert Path(result["report_path"]).exists()
