"""Unit tests for ML evaluation diagnostics."""
from ml_engine.evaluation import evaluate_classification, evaluate_regression_errors


def test_evaluate_classification_and_regression():
    cm = evaluate_classification([0, 0, 1, 2], [0, 1, 1, 2], labels=["LOW", "MEDIUM", "HIGH"])
    assert len(cm["confusion_matrix"]) == 3
    assert cm["labels"] == ["LOW", "MEDIUM", "HIGH"]

    reg = evaluate_regression_errors([10, 20, 30], [12, 18, 33])
    assert reg["max_abs_error"] == 3.0
    assert reg["median_abs_error"] == 2.0
