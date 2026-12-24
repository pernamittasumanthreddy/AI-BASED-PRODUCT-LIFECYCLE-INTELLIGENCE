from django.db.models import Count
from rest_framework import viewsets

from apps.accounts.permissions import IsAdminOrReadOnly
from apps.audit.services import log_audit_event
from .models import Manufacturer, Material, ProductCategory
from .serializers import ManufacturerSerializer, MaterialSerializer, ProductCategorySerializer


class ProductCategoryViewSet(viewsets.ModelViewSet):
    serializer_class = ProductCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["is_active", "supports_battery_health"]
    search_fields = ["name", "code", "description"]
    ordering_fields = ["name", "expected_lifespan_months", "created_at"]

    def get_queryset(self):
        return ProductCategory.objects.annotate(product_count=Count("products", distinct=True)).order_by("name")

    def perform_create(self, serializer):
        obj = serializer.save()
        log_audit_event(self.request.user, "CATEGORY_CREATED", "ProductCategory", str(obj.id), obj.name, self.request)


class ManufacturerViewSet(viewsets.ModelViewSet):
    serializer_class = ManufacturerSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["country"]
    search_fields = ["name", "country", "facility_location"]
    ordering_fields = ["name", "repairability_index"]

    def get_queryset(self):
        return Manufacturer.objects.annotate(product_count=Count("products", distinct=True)).order_by("name")


class MaterialViewSet(viewsets.ModelViewSet):
    serializer_class = MaterialSerializer
    permission_classes = [IsAdminOrReadOnly]
    queryset = Material.objects.all()
    filterset_fields = ["material_class", "recyclability", "is_hazardous"]
    search_fields = ["name", "code", "material_class", "hazard_classification"]
    ordering_fields = ["name", "recovery_rate_pct", "co2_saved_per_kg_recycled"]
