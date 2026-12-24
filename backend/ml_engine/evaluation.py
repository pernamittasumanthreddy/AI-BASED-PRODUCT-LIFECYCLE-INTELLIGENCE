"""Detailed regression residual and classification confusion-matrix diagnostics."""
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix


def evaluate_classification(y_true, y_pred, labels: list[str] | None = None) -> dict:
    cm = confusion_matrix(y_true, y_pred).tolist()
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    return {
        "labels": labels or [str(i) for i in range(len(cm))],
        "confusion_matrix": cm,
        "per_class": {
            k: {m: round(float(val), 4) for m, val in v.items()}
            for k, v in report.items()
            if isinstance(v, dict)
        },
    }


def evaluate_regression_errors(y_true, y_pred) -> dict:
    err = np.asarray(y_pred, dtype=float) - np.asarray(y_true, dtype=float)
    abs_err = np.abs(err)
    return {
        "bias": round(float(err.mean()), 3),
        "median_abs_error": round(float(np.median(abs_err)), 3),
        "p90_abs_error": round(float(np.percentile(abs_err, 90)), 3),
        "max_abs_error": round(float(abs_err.max()), 3),
    }
