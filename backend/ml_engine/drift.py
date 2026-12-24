"""Lightweight covariate drift detection using standardized mean shifts."""


def detect_feature_drift(
    baseline_stats: dict[str, dict[str, float]],
    recent_rows: list[dict],
    z_threshold: float = 1.5,
) -> dict:
    if not recent_rows:
        return {"drifted": False, "features": {}, "flagged_features": []}

    details = {}
    flagged = []
    for feat, stats in baseline_stats.items():
        vals = [float(r[feat]) for r in recent_rows if feat in r and r[feat] is not None]
        if not vals:
            continue
        mean_ref = float(stats.get("mean", 0.0))
        std_ref = max(float(stats.get("std", 1.0)), 1e-6)
        mean_cur = sum(vals) / len(vals)
        z_shift = abs(mean_cur - mean_ref) / std_ref
        is_flagged = z_shift >= z_threshold
        details[feat] = {
            "baseline_mean": round(mean_ref, 3),
            "recent_mean": round(mean_cur, 3),
            "z_shift": round(z_shift, 3),
            "drifted": is_flagged,
        }
        if is_flagged:
            flagged.append(feat)

    return {"drifted": len(flagged) > 0, "flagged_features": flagged, "features": details}
