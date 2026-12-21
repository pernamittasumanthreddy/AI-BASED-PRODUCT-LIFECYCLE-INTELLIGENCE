"""Reusable preprocessing pipeline with imputation, categorical encoding, and scaling."""
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CATEGORICAL_FEATURES = ["category"]
NUMERIC_FEATURES = [
    "age_months",
    "daily_usage_hours",
    "usage_intensity_score",
    "operating_cycles",
    "repair_count",
    "maintenance_frequency_per_year",
    "component_condition_avg",
    "failure_history_count",
    "avg_temperature_c",
    "battery_health_pct",
    "physical_condition_score",
    "expected_lifespan_months",
]


def build_preprocessor(scale_numeric: bool = True) -> ColumnTransformer:
    numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        numeric_steps.append(("scaler", StandardScaler()))

    categorical_steps = [
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ]

    return ColumnTransformer(
        transformers=[
            ("num", Pipeline(numeric_steps), NUMERIC_FEATURES),
            ("cat", Pipeline(categorical_steps), CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )


def get_transformed_feature_names(preprocessor: ColumnTransformer) -> list[str]:
    names = list(NUMERIC_FEATURES)
    cat_encoder = preprocessor.named_transformers_["cat"].named_steps["encoder"]
    names.extend(cat_encoder.get_feature_names_out(CATEGORICAL_FEATURES).tolist())
    return names
