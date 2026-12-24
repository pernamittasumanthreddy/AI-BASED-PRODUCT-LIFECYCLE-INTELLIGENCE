from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminUserRole
from apps.audit.services import log_audit_event
from apps.products.models import Product
from ml_engine.dataset_generator import CATEGORY_PROFILES
from ml_engine.predictor import load_training_summary, predict_lifecycle
from .models import (
    FailureRiskAssessment,
    LifespanPrediction,
    MLModelVersion,
    PredictionLog,
    ProductHealthAssessment,
    Recommendation,
)
from .serializers import (
    FailureRiskAssessmentSerializer,
    LifespanPredictionSerializer,
    MLModelVersionSerializer,
    PredictionLogSerializer,
    ProductHealthAssessmentSerializer,
    RecommendationSerializer,
)
from .services import run_full_product_intelligence, train_and_register_models


class MLModelVersionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MLModelVersionSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = MLModelVersion.objects.all()
    filterset_fields = ["task", "is_active", "model_key"]

    @action(detail=False, methods=["get"])
    def leaderboard(self, request):
        regs = list(MLModelVersion.objects.filter(task="regression"))
        clfs = list(MLModelVersion.objects.filter(task="classification"))
        regs.sort(key=lambda m: float((m.metrics or {}).get("r2", -1)), reverse=True)
        clfs.sort(key=lambda m: float((m.metrics or {}).get("f1_score", -1)), reverse=True)
        return Response({
            "regressors": MLModelVersionSerializer(regs[:15], many=True).data,
            "classifiers": MLModelVersionSerializer(clfs[:15], many=True).data,
        })

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny])
    def summary(self, request):
        summary = load_training_summary(settings.ML_MODELS_DIR)
        if not summary:
            return Response({"trained": False, "detail": "No trained models yet."})
        return Response({"trained": True, **summary})

    @action(detail=False, methods=["post"], permission_classes=[IsAdminUserRole])
    def train(self, request):
        force = bool(request.data.get("regenerate_dataset", False))
        summary = train_and_register_models(force_regenerate=force)
        log_audit_event(
            request.user, "ML_MODELS_TRAINED", "MLModelVersion", summary["version"],
            f"Retrained all 5 local ML models (best reg: {summary['best_regressor']}, best clf: {summary['best_classifier']})",
            request,
        )
        return Response(summary, status=status.HTTP_200_OK)


class ProductIntelligenceView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        health = product.health_assessments.first()
        lifespan = product.lifespan_predictions.first()
        risk = product.failure_risk_assessments.first()
        rec = product.recommendations.filter(status="ACTIVE").first() or product.recommendations.first()
        return Response(
            {
                "health": ProductHealthAssessmentSerializer(health).data if health else None,
                "lifespan": LifespanPredictionSerializer(lifespan).data if lifespan else None,
                "risk": FailureRiskAssessmentSerializer(risk).data if risk else None,
                "recommendation": RecommendationSerializer(rec).data if rec else None,
            }
        )

    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        result = run_full_product_intelligence(product, user=request.user)
        return Response(result, status=status.HTTP_200_OK)


class ReassessHighRiskView(APIView):
    """Re-run local ML pipeline across all currently elevated-risk assets (admins only)."""
    permission_classes = [IsAdminUserRole]

    def post(self, request):
        qs = Product.objects.filter(is_archived=False, failure_risk_level__in=["HIGH", "CRITICAL"])[:25]
        count = 0
        for prod in qs:
            run_full_product_intelligence(prod, user=request.user)
            count += 1
        return Response({"reassessed": count})


class SimulatePredictionView(APIView):
    """Interactive local ML simulator allowing what-if lifespan & failure risk testing."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        data = request.data
        category = data.get("category", "Laptops")
        profile = CATEGORY_PROFILES.get(category, CATEGORY_PROFILES["Laptops"])
        features = {
            "category": category,
            "age_months": float(data.get("age_months", 24)),
            "daily_usage_hours": float(data.get("daily_usage_hours", profile["daily_hrs"])),
            "usage_intensity_score": int(data.get("usage_intensity_score", 2)),
            "operating_cycles": int(data.get("operating_cycles", 800)),
            "repair_count": int(data.get("repair_count", 1)),
            "maintenance_frequency_per_year": float(data.get("maintenance_frequency_per_year", 1.5)),
            "component_condition_avg": float(data.get("component_condition_avg", 76)),
            "failure_history_count": int(data.get("failure_history_count", 0)),
            "avg_temperature_c": float(data.get("avg_temperature_c", profile["avg_temp"])),
            "battery_health_pct": float(data.get("battery_health_pct", 84 if profile["has_battery"] else 100)),
            "physical_condition_score": float(data.get("physical_condition_score", 80)),
            "expected_lifespan_months": float(data.get("expected_lifespan_months", profile["base_life"])),
        }
        result = predict_lifecycle(features, settings.ML_MODELS_DIR)
        PredictionLog.objects.create(
            user=request.user,
            mode="simulation",
            input_features=features,
            output_summary={
                "rul_months": result["predicted_remaining_useful_life_months"],
                "risk_level": result["failure_risk_level"],
                "failure_probability": result["failure_probability"],
            },
        )
        return Response(result, status=status.HTTP_200_OK)


class HealthAssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProductHealthAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "grade"]
    queryset = ProductHealthAssessment.objects.select_related("product")


class LifespanPredictionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LifespanPredictionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "recommended_maintenance_priority"]
    queryset = LifespanPrediction.objects.select_related("product")


class FailureRiskViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = FailureRiskAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "risk_level", "inspection_priority"]
    queryset = FailureRiskAssessment.objects.select_related("product")


class RecommendationViewSet(viewsets.ModelViewSet):
    serializer_class = RecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "action", "status"]
    search_fields = ["product__product_code", "product__name", "action_label"]
    queryset = Recommendation.objects.select_related("product__category")

    @action(detail=False, methods=["get"])
    def summary(self, request):
        from django.db.models import Count, Sum
        active = Recommendation.objects.filter(status="ACTIVE")
        by_action = list(active.values("action", "action_label").annotate(count=Count("id")).order_by("-count"))
        agg = active.aggregate(savings=Sum("net_savings_if_repaired_usd"), co2=Sum("estimated_co2_avoided_kg"))
        return Response({
            "active_count": active.count(),
            "total_potential_savings_usd": round(float(agg["savings"] or 0), 2),
            "total_estimated_co2_avoided_kg": round(float(agg["co2"] or 0), 2),
            "by_action": by_action,
        })


class PredictionLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PredictionLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["mode", "product"]
    queryset = PredictionLog.objects.select_related("product")
