"""Tests for ML leaderboard and recommendation summary endpoints."""
import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.intelligence.models import MLModelVersion


@pytest.mark.django_db
def test_ml_leaderboard_ranks_models():
    admin = User.objects.create_superuser(email="lb@test.local", password="Password!1")
    MLModelVersion.objects.create(model_key="rf", name="RF", task="regression", version="v1", artifact_filename="a.joblib", metrics={"r2": 0.91})
    MLModelVersion.objects.create(model_key="xgb", name="XGB", task="regression", version="v1", artifact_filename="b.joblib", metrics={"r2": 0.97}, is_active=True)
    MLModelVersion.objects.create(model_key="dt", name="DT", task="classification", version="v1", artifact_filename="c.joblib", metrics={"f1_score": 0.78})
    MLModelVersion.objects.create(model_key="rfc", name="RFC", task="classification", version="v1", artifact_filename="d.joblib", metrics={"f1_score": 0.85}, is_active=True)

    client = APIClient()
    client.force_authenticate(user=admin)
    resp = client.get("/api/intelligence/models/leaderboard/")
    assert resp.status_code == 200
    assert resp.data["regressors"][0]["model_key"] == "xgb"
    assert resp.data["classifiers"][0]["model_key"] == "rfc"
    rec_sum = client.get("/api/intelligence/recommendations/summary/")
    assert rec_sum.status_code == 200
    assert "active_count" in rec_sum.data
