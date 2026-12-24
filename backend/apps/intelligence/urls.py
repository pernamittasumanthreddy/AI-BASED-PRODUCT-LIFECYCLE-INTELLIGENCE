from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    FailureRiskViewSet,
    HealthAssessmentViewSet,
    LifespanPredictionViewSet,
    MLModelVersionViewSet,
    PredictionLogViewSet,
    ProductIntelligenceView,
    ReassessHighRiskView,
    RecommendationViewSet,
    SimulatePredictionView,
)

router = DefaultRouter()
router.register("models", MLModelVersionViewSet, basename="ml-model")
router.register("health", HealthAssessmentViewSet, basename="health-assessment")
router.register("lifespan", LifespanPredictionViewSet, basename="lifespan-prediction")
router.register("risks", FailureRiskViewSet, basename="failure-risk")
router.register("recommendations", RecommendationViewSet, basename="recommendation")
router.register("logs", PredictionLogViewSet, basename="prediction-log")

urlpatterns = [
    path("product/<uuid:product_id>/", ProductIntelligenceView.as_view(), name="product-intelligence"),
    path("simulate/", SimulatePredictionView.as_view(), name="simulate-prediction"),
    path("reassess_high_risk/", ReassessHighRiskView.as_view(), name="reassess-high-risk"),
    path("", include(router.urls)),
]
