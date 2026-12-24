from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CategoryMatrixView, DashboardView, FullAnalyticsView, PublicOverviewView, ReportViewSet

router = DefaultRouter()
router.register("reports", ReportViewSet, basename="report")

urlpatterns = [
    path("public-overview/", PublicOverviewView.as_view(), name="public-overview"),
    path("dashboard/", DashboardView.as_view(), name="role-dashboard"),
    path("overview/", FullAnalyticsView.as_view(), name="full-analytics"),
    path("category_matrix/", CategoryMatrixView.as_view(), name="category-matrix"),
    path("", include(router.urls)),
]
