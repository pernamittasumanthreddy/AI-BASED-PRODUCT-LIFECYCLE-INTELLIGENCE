from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ManufacturerViewSet, MaterialViewSet, ProductCategoryViewSet

router = DefaultRouter()
router.register("categories", ProductCategoryViewSet, basename="category")
router.register("manufacturers", ManufacturerViewSet, basename="manufacturer")
router.register("materials", MaterialViewSet, basename="material")

urlpatterns = [path("", include(router.urls))]
