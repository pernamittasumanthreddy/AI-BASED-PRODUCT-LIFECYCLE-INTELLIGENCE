"""Validation gate for locally imported ML lifecycle datasets."""
import pandas as pd
from .dataset_generator import FEATURE_COLUMNS


def validate_training_dataframe(df: pd.DataFrame, max_missing_pct: float = 0.25) -> dict:
    errors = []
    warnings = []
    missing_cols = [c for c in FEATURE_COLUMNS if c not in df.columns]
    if missing_cols:
        errors.append(f"Missing required feature columns: {missing_cols}")

    leakage_cols = [c for c in FEATURE_COLUMNS if c.startswith("target_")]
    if leakage_cols:
        errors.append(f"Leakage detected in FEATURE_COLUMNS: {leakage_cols}")

    for col in FEATURE_COLUMNS:
        if col not in df.columns:
            continue
        null_frac = float(df[col].isna().mean())
        if null_frac > max_missing_pct:
            errors.append(f"Column '{col}' exceeds {max_missing_pct*100:.0f}% missing values ({null_frac*100:.1f}%).")
        elif null_frac > 0:
            warnings.append(f"Column '{col}' has {null_frac*100:.1f}% missing values (will be imputed).")

    if "battery_health_pct" in df.columns:
        bad_batt = int(((df["battery_health_pct"] < 0) | (df["battery_health_pct"] > 100)).sum())
        if bad_batt:
            errors.append(f"{bad_batt} rows have battery_health_pct outside [0, 100].")

    return {"valid": len(errors) == 0, "row_count": int(len(df)), "errors": errors, "warnings": warnings}
