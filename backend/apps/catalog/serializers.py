from rest_framework import serializers
from .models import Manufacturer, Material, ProductCategory


class ProductCategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = ProductCategory
        fields = [
            "id",
            "name",
            "slug",
            "code",
            "description",
            "expected_lifespan_months",
            "avg_replacement_cost",
            "avg_embodied_co2_kg",
            "avg_weight_kg",
            "maintenance_interval_months",
            "supports_battery_health",
            "supports_temperature",
            "custom_attributes_schema",
            "icon_name",
            "is_active",
            "product_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ManufacturerSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Manufacturer
        fields = [
            "id",
            "name",
            "country",
            "facility_location",
            "iso_certifications",
            "repairability_index",
            "website_note",
            "product_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MaterialSerializer(serializers.ModelSerializer):
    recyclability_display = serializers.CharField(source="get_recyclability_display", read_only=True)

    class Meta:
        model = Material
        fields = [
            "id",
            "name",
            "code",
            "material_class",
            "recyclability",
            "recyclability_display",
            "recovery_rate_pct",
            "is_hazardous",
            "hazard_classification",
            "handling_guidelines",
            "co2_saved_per_kg_recycled",
            "recovery_value_per_kg_usd",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
