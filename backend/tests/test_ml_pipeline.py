"""ML dataset integrity, anti-leakage, and preprocessing pipeline tests."""
import pandas as pd

from ml_engine.dataset_generator import FEATURE_COLUMNS, generate_synthetic_datasets
from ml_engine.preprocessing import build_preprocessor, get_transformed_feature_names


def test_no_target_columns_in_features():
    for col in FEATURE_COLUMNS:
        assert not col.startswith("target_"), f"Potential target leakage column: {col}"


def test_synthetic_generator_is_deterministic_and_labeled(tmp_path):
    d1 = tmp_path / "run1"
    d2 = tmp_path / "run2"
    m1 = generate_synthetic_datasets(d1, n_samples=160, seed=123)
    m2 = generate_synthetic_datasets(d2, n_samples=160, seed=123)
    assert m1["data_source"] == "synthetic"
    assert m1["splits"] == m2["splits"]
    df1 = pd.read_csv(d1 / "lifecycle_train_synthetic.csv")
    df2 = pd.read_csv(d2 / "lifecycle_train_synthetic.csv")
    assert (df1["data_source"] == "synthetic").all()
    pd.testing.assert_frame_equal(df1, df2)


def test_preprocessor_transforms_cleanly(tmp_path):
    generate_synthetic_datasets(tmp_path, n_samples=120, seed=7)
    df = pd.read_csv(tmp_path / "lifecycle_train_synthetic.csv")
    prep = build_preprocessor(scale_numeric=True)
    X_t = prep.fit_transform(df[FEATURE_COLUMNS])
    names = get_transformed_feature_names(prep)
    assert X_t.shape == (len(df), len(names))
