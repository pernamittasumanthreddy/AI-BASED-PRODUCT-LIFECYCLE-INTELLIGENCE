"""
Reproducible local synthetic dataset generator for training, validating, and testing
Product Lifecycle Intelligence ML models across all 8 supported product categories.

SYNTHETIC DATA NOTICE:
All generated records are clearly tagged `data_source='synthetic'` and model realistic
physical degradation heuristics. No future outcome values are included inside feature
columns to prevent data leakage.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

CATEGORY_PROFILES = {
    "Laptops": {"base_life": 60, "base_cost": 1200, "has_battery": True, "avg_temp": 48, "daily_hrs": 7.5},
    "Smartphones": {"base_life": 42, "base_cost": 750, "has_battery": True, "avg_temp": 34, "daily_hrs": 5.5},
    "Batteries": {"base_life": 48, "base_cost": 280, "has_battery": True, "avg_temp": 31, "daily_hrs": 10.0},
    "Computer components": {"base_life": 72, "base_cost": 420, "has_battery": False, "avg_temp": 55, "daily_hrs": 9.0},
    "Household appliances": {"base_life": 120, "base_cost": 850, "has_battery": False, "avg_temp": 38, "daily_hrs": 3.5},
    "Industrial equipment": {"base_life": 144, "base_cost": 4800, "has_battery": False, "avg_temp": 62, "daily_hrs": 14.0},
    "Electronic accessories": {"base_life": 40, "base_cost": 110, "has_battery": True, "avg_temp": 29, "daily_hrs": 6.0},
    "Office equipment": {"base_life": 84, "base_cost": 690, "has_battery": False, "avg_temp": 36, "daily_hrs": 6.5},
}

FEATURE_COLUMNS = [
    "category",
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


def generate_synthetic_datasets(output_dir: Path, n_samples: int = 3200, seed: int = 42) -> dict:
    """Generate stratified train (70%), validation (15%), and test (15%) CSV datasets."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    categories = list(CATEGORY_PROFILES.keys())
    rows = []

    for i in range(n_samples):
        cat = categories[i % len(categories)]
        profile = CATEGORY_PROFILES[cat]
        base_life = profile["base_life"]

        age_months = float(np.clip(rng.uniform(2, base_life * 1.15), 1, base_life * 1.25))
        usage_intensity_score = int(rng.choice([1, 2, 3, 4], p=[0.20, 0.42, 0.28, 0.10]))
        intensity_mult = {1: 0.65, 2: 1.0, 3: 1.38, 4: 1.75}[usage_intensity_score]
        daily_usage_hours = float(np.clip(rng.normal(profile["daily_hrs"] * intensity_mult, 1.8), 0.5, 23.5))
        operating_cycles = int(max(10, age_months * 28 * intensity_mult * rng.uniform(0.7, 1.3)))

        maint_freq = float(np.clip(rng.normal(1.6, 0.9), 0.0, 6.0))
        wear_ratio = age_months / base_life

        # Realistic prior fault / repair counts driven by age, intensity, and poor maintenance
        expected_repairs = max(0.0, (wear_ratio * 2.1 * intensity_mult) - (maint_freq * 0.35))
        repair_count = int(np.clip(rng.poisson(expected_repairs), 0, 12))
        failure_history = int(np.clip(rng.binomial(max(repair_count, 1), 0.42), 0, repair_count))

        avg_temp = float(np.clip(rng.normal(profile["avg_temp"] + (usage_intensity_score - 2) * 5.2, 6.5), 16, 96))

        if profile["has_battery"]:
            batt_drop = wear_ratio * 34 * intensity_mult + (avg_temp - 30) * 0.28 + rng.normal(0, 4.5)
            battery_health = float(np.clip(100 - batt_drop + maint_freq * 2.1, 28, 100))
        else:
            battery_health = 100.0  # Sentinel for non-battery assets (encoded cleanly alongside category)

        comp_cond = float(
            np.clip(
                98 - wear_ratio * 42 * intensity_mult - repair_count * 4.2 + maint_freq * 4.8 + rng.normal(0, 6.0),
                12,
                100,
            )
        )
        phys_cond = float(
            np.clip(
                96 - wear_ratio * 32 - repair_count * 3.0 + maint_freq * 2.5 + rng.normal(0, 7.0),
                18,
                100,
            )
        )

        # Ground-truth remaining useful life (months) with realistic noise
        total_life = (
            base_life
            * (1.0 + 0.06 * min(maint_freq, 4) - 0.11 * (usage_intensity_score - 2))
            - repair_count * 2.2
            - max(0, avg_temp - profile["avg_temp"]) * 0.35
            + (comp_cond - 65) * 0.16
            + rng.normal(0, base_life * 0.06)
        )
        if profile["has_battery"]:
            total_life += (battery_health - 80) * 0.22
        total_life = float(np.clip(total_life, age_months + 0.5 if age_months < base_life * 0.8 else 4.0, base_life * 1.45))
        remaining_useful_life = float(max(0.0, total_life - age_months))

        # Ground-truth failure risk class (0=LOW, 1=MEDIUM, 2=HIGH, 3=CRITICAL)
        latent_risk = (
            0.35 * np.clip(wear_ratio, 0, 1.4)
            + 0.22 * (1 - comp_cond / 100.0)
            + 0.14 * min(repair_count / 6.0, 1.0)
            + 0.12 * min(failure_history / 4.0, 1.0)
            + 0.10 * ((usage_intensity_score - 1) / 3.0)
            + 0.07 * (1 - battery_health / 100.0)
            - 0.06 * min(maint_freq / 4.0, 1.0)
            + rng.normal(0, 0.05)
        )
        if latent_risk < 0.30:
            risk_label = 0  # LOW
        elif latent_risk < 0.48:
            risk_label = 1  # MEDIUM
        elif latent_risk < 0.65:
            risk_label = 2  # HIGH
        else:
            risk_label = 3  # CRITICAL

        failure_within_12m = int(latent_risk >= 0.48)

        # Ground-truth health category
        if comp_cond >= 82:
            health_grade = "EXCELLENT"
        elif comp_cond >= 66:
            health_grade = "GOOD"
        elif comp_cond >= 48:
            health_grade = "MODERATE"
        elif comp_cond >= 30:
            health_grade = "POOR"
        else:
            health_grade = "CRITICAL"

        rows.append(
            {
                "record_id": f"SYN-{i + 1:05d}",
                "data_source": "synthetic",
                "category": cat,
                "age_months": round(age_months, 2),
                "daily_usage_hours": round(daily_usage_hours, 2),
                "usage_intensity_score": usage_intensity_score,
                "operating_cycles": operating_cycles,
                "repair_count": repair_count,
                "maintenance_frequency_per_year": round(maint_freq, 2),
                "component_condition_avg": round(comp_cond, 2),
                "failure_history_count": failure_history,
                "avg_temperature_c": round(avg_temp, 1),
                "battery_health_pct": round(battery_health, 2),
                "physical_condition_score": round(phys_cond, 2),
                "expected_lifespan_months": base_life,
                # Target columns (strictly excluded from features during training!)
                "target_total_lifespan_months": round(total_life, 2),
                "target_rul_months": round(remaining_useful_life, 2),
                "target_failure_risk_class": risk_label,
                "target_failure_binary": failure_within_12m,
                "target_health_grade": health_grade,
            }
        )

    df = pd.DataFrame(rows).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    n_train = int(len(df) * 0.70)
    n_val = int(len(df) * 0.15)

    train_df = df.iloc[:n_train]
    val_df = df.iloc[n_train : n_train + n_val]
    test_df = df.iloc[n_train + n_val :]

    train_path = output_dir / "lifecycle_train_synthetic.csv"
    val_path = output_dir / "lifecycle_val_synthetic.csv"
    test_path = output_dir / "lifecycle_test_synthetic.csv"
    full_path = output_dir / "lifecycle_full_synthetic.csv"

    train_df.to_csv(train_path, index=False)
    val_df.to_csv(val_path, index=False)
    test_df.to_csv(test_path, index=False)
    df.to_csv(full_path, index=False)

    manifest = {
        "data_source": "synthetic",
        "notice": "Generated locally using documented physical degradation heuristics. Not field telemetry.",
        "seed": seed,
        "total_rows": len(df),
        "splits": {"train": len(train_df), "validation": len(val_df), "test": len(test_df)},
        "features": FEATURE_COLUMNS,
        "categories": categories,
    }
    (output_dir / "dataset_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
