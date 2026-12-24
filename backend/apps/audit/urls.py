from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, DiagnosticsView, HealthCheckView, NotificationViewSet, SystemSettingViewSet

router = DefaultRouter()
router.register("logs", AuditLogViewSet, basename="audit-log")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("settings", SystemSettingViewSet, basename="system-setting")

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="api-health"),
    path("diagnostics/", DiagnosticsView.as_view(), name="api-diagnostics"),
    path("", include(router.urls)),
]
