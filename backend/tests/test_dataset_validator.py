"""Unit tests for local ML dataset validator."""
import pandas as pd
from ml_engine.dataset_generator import generate_synthetic_datasets
from ml_engine.dataset_validator import validate_training_dataframe


def test_validate_training_dataframe(tmp_path):
    generate_synthetic_datasets(tmp_path, n_samples=80, seed=11)
    df = pd.read_csv(tmp_path / "lifecycle_train_synthetic.csv")
    ok = validate_training_dataframe(df)
    assert ok["valid"] is True

    bad = df.drop(columns=["age_months"]).copy()
    bad.loc[0, "battery_health_pct"] = 140
    res = validate_training_dataframe(bad)
    assert res["valid"] is False
    assert len(res["errors"]) >= 2
