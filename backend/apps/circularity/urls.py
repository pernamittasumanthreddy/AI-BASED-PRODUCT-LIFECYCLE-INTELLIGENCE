from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    RecyclingFacilityViewSet,
    RecyclingRecordViewSet,
    RefurbishmentRecordViewSet,
    SustainabilityMetricViewSet,
)

router = DefaultRouter()
router.register("refurbishments", RefurbishmentRecordViewSet, basename="refurbishment")
router.register("facilities", RecyclingFacilityViewSet, basename="recycling-facility")
router.register("recycling", RecyclingRecordViewSet, basename="recycling-record")
router.register("sustainability", SustainabilityMetricViewSet, basename="sustainability")

urlpatterns = [path("", include(router.urls))]
