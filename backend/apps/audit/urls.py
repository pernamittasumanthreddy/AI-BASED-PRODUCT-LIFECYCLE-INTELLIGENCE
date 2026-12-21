from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AuditLogViewSet, HealthCheckView, NotificationViewSet, SystemSettingViewSet

router = DefaultRouter()
router.register("logs", AuditLogViewSet, basename="audit-log")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("settings", SystemSettingViewSet, basename="system-setting")

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="api-health"),
    path("", include(router.urls)),
]
