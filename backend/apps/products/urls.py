from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ProductComponentViewSet, ProductLifecycleEventViewSet, ProductViewSet

router = DefaultRouter()
router.register("items", ProductViewSet, basename="product")
router.register("components", ProductComponentViewSet, basename="component")
router.register("lifecycle-events", ProductLifecycleEventViewSet, basename="lifecycle-event")

urlpatterns = [path("", include(router.urls))]
