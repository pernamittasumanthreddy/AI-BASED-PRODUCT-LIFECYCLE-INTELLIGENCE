from rest_framework import serializers
from .models import RecyclingFacility, RecyclingRecord, RefurbishmentRecord, SustainabilityMetric


class RefurbishmentRecordSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    category_name = serializers.CharField(source="product.category.name", read_only=True)
    managed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = RefurbishmentRecord
        fields = [
            "id", "product", "product_code", "product_name", "category_name",
            "managed_by", "managed_by_name", "status", "is_eligible", "required_components",
            "estimated_cost_usd", "actual_cost_usd", "predicted_lifespan_gain_months",
            "post_refurb_health_score", "reuse_suitability_score", "certification_grade",
            "start_date", "completed_date", "notes", "created_at",
        ]
        read_only_fields = ["id", "managed_by", "created_at"]

    def get_managed_by_name(self, obj):
        return (obj.managed_by.get_full_name().strip() or obj.managed_by.email) if obj.managed_by else "System"


class RecyclingFacilitySerializer(serializers.ModelSerializer):
    record_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = RecyclingFacility
        fields = [
            "id", "name", "certification", "city", "country", "accepts_hazardous",
            "accepts_batteries", "material_recovery_rate_pct", "contact_email",
            "is_active", "record_count", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class RecyclingRecordSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = RecyclingRecord
        fields = [
            "id", "product", "product_code", "product_name", "facility", "facility_name",
            "processed_by", "processed_date", "disposition_type", "total_weight_kg",
            "recovered_material_kg", "reusable_components_count", "contains_hazardous_materials",
            "hazardous_handling_verified", "estimated_co2_saved_kg", "recovery_value_usd",
            "certificate_reference", "disposal_documentation", "created_at",
        ]
        read_only_fields = ["id", "processed_by", "created_at"]

    def validate(self, attrs):
        product = attrs.get("product")
        facility = attrs.get("facility")
        contains_haz = attrs.get("contains_hazardous_materials", False)
        haz_verified = attrs.get("hazardous_handling_verified", False)
        disposition = attrs.get("disposition_type", "RECYCLED")

        if product and product.components.filter(is_hazardous=True).exists():
            contains_haz = True
            attrs["contains_hazardous_materials"] = True

        if contains_haz:
            if facility and not facility.accepts_hazardous:
                raise serializers.ValidationError(
                    {"facility": "Safety safeguard: this product contains hazardous materials and requires a certified hazardous-accepting facility."}
                )
            if disposition == "CONTROLLED_DISPOSAL" and not haz_verified:
                raise serializers.ValidationError(
                    {"hazardous_handling_verified": "Hazardous material handling compliance must be verified before disposal."}
                )
        return attrs


class SustainabilityMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = SustainabilityMetric
        fields = "__all__"
