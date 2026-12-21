from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    ComponentReplacementViewSet,
    InspectionRecordViewSet,
    MaintenanceRecordViewSet,
    RepairRecordViewSet,
    UsageRecordViewSet,
)

router = DefaultRouter()
router.register("usage", UsageRecordViewSet, basename="usage")
router.register("maintenance", MaintenanceRecordViewSet, basename="maintenance")
router.register("repairs", RepairRecordViewSet, basename="repair")
router.register("inspections", InspectionRecordViewSet, basename="inspection")
router.register("replacements", ComponentReplacementViewSet, basename="replacement")

urlpatterns = [path("", include(router.urls))]
