"""Domain orchestration bridging Product database records with local ML models."""
from django.conf import settings
from django.db import models as db_models

from ml_engine.health_engine import calculate_health_score
from ml_engine.predictor import clear_model_cache, predict_lifecycle
from ml_engine.recommendation_engine import generate_recommendation
from ml_engine.trainer import train_all_models

from .models import (
    FailureRiskAssessment,
    LifespanPrediction,
    MLModelVersion,
    PredictionLog,
    ProductHealthAssessment,
    Recommendation,
)

USAGE_TO_INTENSITY_NUM = {"LIGHT": 1, "MODERATE": 2, "HEAVY": 3, "CONTINUOUS": 4}
COND_TO_SCORE = {"EXCELLENT": 94.0, "GOOD": 78.0, "MODERATE": 60.0, "POOR": 38.0, "CRITICAL": 20.0}


def extract_product_features(product) -> dict:
    """Build leakage-free ML feature dictionary strictly from current/historical state."""
    components = list(product.components.all())
    comp_avg = (
        sum(float(c.health_score) for c in components) / len(components)
        if components
        else COND_TO_SCORE.get(product.current_condition, 75.0)
    )
    usage_qs = product.usage_records.all()[:10]
    if usage_qs:
        avg_daily_hours = sum(float(u.daily_usage_hours) for u in usage_qs) / len(usage_qs)
        max_cycles = max(u.operating_cycles for u in usage_qs)
        temps = [float(u.avg_temperature_c) for u in usage_qs if u.avg_temperature_c is not None]
        avg_temp = sum(temps) / len(temps) if temps else 38.0
        phys_score = COND_TO_SCORE.get(usage_qs[0].physical_condition, COND_TO_SCORE.get(product.current_condition, 75.0))
    else:
        intensity_defaults = {"LIGHT": 3.5, "MODERATE": 6.5, "HEAVY": 10.5, "CONTINUOUS": 16.0}
        avg_daily_hours = intensity_defaults.get(product.usage_intensity, 6.5)
        max_cycles = int(product.age_months * 28 * USAGE_TO_INTENSITY_NUM.get(product.usage_intensity, 2) * 0.7)
        avg_temp = 42.0 if product.usage_intensity in ("HEAVY", "CONTINUOUS") else 35.0
        phys_score = COND_TO_SCORE.get(product.current_condition, 75.0)

    repair_count = product.repair_records.count()
    failure_count = product.repair_records.filter(severity__in=["MAJOR", "CRITICAL"]).count()
    maint_count = product.maintenance_records.filter(status="COMPLETED").count()
    years_active = max(0.5, product.age_months / 12.0)
    maint_freq = round(maint_count / years_active, 2)

    batt_health = float(product.latest_battery_health_pct) if product.latest_battery_health_pct is not None else 100.0

    return {
        "category": product.category.name,
        "age_months": round(product.age_months, 2),
        "daily_usage_hours": round(avg_daily_hours, 2),
        "usage_intensity_score": USAGE_TO_INTENSITY_NUM.get(product.usage_intensity, 2),
        "operating_cycles": int(max_cycles),
        "repair_count": repair_count,
        "maintenance_frequency_per_year": maint_freq,
        "component_condition_avg": round(comp_avg, 2),
        "failure_history_count": failure_count,
        "avg_temperature_c": round(avg_temp, 1),
        "battery_health_pct": round(batt_health, 2),
        "physical_condition_score": round(phys_score, 2),
        "expected_lifespan_months": int(product.category.expected_lifespan_months),
    }


def train_and_register_models(force_regenerate: bool = False) -> dict:
    summary = train_all_models(
        datasets_dir=settings.ML_DATASETS_DIR,
        models_dir=settings.ML_MODELS_DIR,
        force_regenerate=force_regenerate,
    )
    clear_model_cache()
    MLModelVersion.objects.update(is_active=False)

    for section in ("regressors", "classifiers"):
        best_key = summary["best_regressor"] if section == "regressors" else summary["best_classifier"]
        for key, meta in summary[section].items():
            MLModelVersion.objects.create(
                model_key=key,
                name=meta["name"],
                task=meta["task"],
                version=meta["version"],
                artifact_filename=meta["artifact_path"],
                metrics=meta["metrics"],
                feature_importances=meta["feature_importances"],
                training_rows=meta["training_rows"],
                test_rows=meta["test_rows"],
                training_seconds=meta["training_seconds"],
                data_source=summary.get("data_source", "synthetic"),
                is_active=(key == best_key),
            )
    return summary


def run_full_product_intelligence(product, user=None) -> dict:
    """Execute transparent health scoring, local ML prediction, failure risk, and recommendation."""
    components = list(product.components.all())
    comp_avg = (
        sum(float(c.health_score) for c in components) / len(components)
        if components
        else COND_TO_SCORE.get(product.current_condition, 75.0)
    )
    repair_count = product.repair_records.count()
    maint_count = product.maintenance_records.filter(status="COMPLETED").count()
    failure_count = product.repair_records.filter(severity__in=["MAJOR", "CRITICAL"]).count()

    health = calculate_health_score(
        age_months=product.age_months,
        expected_lifespan_months=product.category.expected_lifespan_months,
        usage_intensity=product.usage_intensity,
        repair_count=repair_count,
        maintenance_count=maint_count,
        component_health_avg=comp_avg,
        physical_condition=product.current_condition,
        failure_count=failure_count,
        battery_health_pct=(
            float(product.latest_battery_health_pct) if product.latest_battery_health_pct is not None else None
        ),
    )

    health_obj = ProductHealthAssessment.objects.create(
        product=product,
        overall_score=health["overall_score"],
        grade=health["grade"],
        factor_breakdown=health["factor_breakdown"],
        methodology=health["methodology"],
        assessed_by=user if user and getattr(user, "is_authenticated", False) else None,
    )

    features = extract_product_features(product)
    pred_result = predict_lifecycle(features, settings.ML_MODELS_DIR)

    lifespan_obj = LifespanPrediction.objects.create(
        product=product,
        model_version=pred_result["model_version"],
        regressor_name=pred_result["regressor_used"],
        predicted_total_lifespan_months=pred_result["predicted_total_lifespan_months"],
        predicted_rul_months=pred_result["predicted_remaining_useful_life_months"],
        all_regressor_estimates=pred_result["all_regressor_estimates"],
        recommended_maintenance_priority=pred_result["recommended_maintenance_priority"],
        feature_snapshot=features,
    )

    preventive_text = {
        "CRITICAL": "Immediate technical inspection and quarantine recommended; evaluate refurbishment or safe recycling.",
        "HIGH": "Schedule priority diagnostic inspection within 14 days and prepare replacement components.",
        "MEDIUM": "Add to next preventive maintenance window and monitor operating temperatures/cycles.",
        "LOW": "Continue standard annual preventive maintenance cadence.",
    }[pred_result["failure_risk_level"]]

    risk_obj = FailureRiskAssessment.objects.create(
        product=product,
        model_version=pred_result["model_version"],
        classifier_name=pred_result["classifier_used"],
        risk_level=pred_result["failure_risk_level"],
        risk_probability=pred_result["failure_probability"],
        class_probabilities=pred_result["risk_class_probabilities"],
        contributing_factors=pred_result["contributing_factors"],
        inspection_priority=pred_result["recommended_maintenance_priority"],
        preventive_action=preventive_text,
    )

    degraded = [
        {"name": c.name, "health": float(c.health_score), "cost": float(c.replacement_cost_usd)}
        for c in components
        if float(c.health_score) < 62 or c.status == "DEGRADED"
    ]
    has_haz = any(c.is_hazardous for c in components)
    all_available = all(c.is_available_in_stock for c in components if float(c.health_score) < 62) if degraded else True
    rep_cost = sum(d["cost"] for d in degraded) if degraded else float(product.estimated_replacement_cost_usd or product.category.avg_replacement_cost) * 0.16

    rec_result = generate_recommendation(
        health_score=health["overall_score"],
        rul_months=pred_result["predicted_remaining_useful_life_months"],
        failure_risk_level=pred_result["failure_risk_level"],
        estimated_repair_cost_usd=rep_cost,
        replacement_cost_usd=float(product.estimated_replacement_cost_usd or product.category.avg_replacement_cost),
        embodied_co2_kg=float(product.category.avg_embodied_co2_kg),
        degraded_components=degraded,
        has_hazardous_materials=has_haz,
        all_parts_available=all_available,
    )

    Recommendation.objects.filter(product=product, status="ACTIVE").update(status="DISMISSED")
    rec_obj = Recommendation.objects.create(
        product=product,
        action=rec_result["action"],
        action_label=rec_result["action_label"],
        confidence=rec_result["confidence"],
        repair_cost_usd=rec_result["repair_cost_usd"],
        refurbish_cost_usd=rec_result["refurbish_cost_usd"],
        replacement_cost_usd=rec_result["replacement_cost_usd"],
        repair_vs_replace_ratio=rec_result["repair_vs_replace_ratio"],
        net_savings_if_repaired_usd=rec_result["net_savings_if_repaired_usd"],
        estimated_co2_avoided_kg=rec_result["estimated_co2_avoided_kg"],
        reasons=rec_result["reasons"],
        environmental_note=rec_result["environmental_note"],
    )

    # Sync denormalized summary fields on Product for fast filtering and tables
    product.current_health_score = health["overall_score"]
    product.current_condition = health["grade"]
    product.remaining_useful_life_months = pred_result["predicted_remaining_useful_life_months"]
    product.failure_risk_level = pred_result["failure_risk_level"]
    product.failure_probability = pred_result["failure_probability"]
    product.save(
        update_fields=[
            "current_health_score",
            "current_condition",
            "remaining_useful_life_months",
            "failure_risk_level",
            "failure_probability",
            "updated_at",
        ]
    )

    PredictionLog.objects.create(
        product=product,
        user=user if user and getattr(user, "is_authenticated", False) else None,
        mode="product",
        input_features=features,
        output_summary={
            "health_score": health["overall_score"],
            "rul_months": pred_result["predicted_remaining_useful_life_months"],
            "risk_level": pred_result["failure_risk_level"],
            "recommendation": rec_result["action"],
        },
    )

    return {
        "health": health,
        "prediction": pred_result,
        "recommendation": rec_result,
        "ids": {
            "health_id": str(health_obj.id),
            "lifespan_id": str(lifespan_obj.id),
            "risk_id": str(risk_obj.id),
            "recommendation_id": str(rec_obj.id),
        },
    }
