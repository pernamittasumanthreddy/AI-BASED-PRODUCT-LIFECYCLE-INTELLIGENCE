from rest_framework import serializers
from .models import (
    LifecycleStage,
    Product,
    ProductComponent,
    ProductLifecycleEvent,
    ProductOwnership,
)


class ProductComponentSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source="material.name", read_only=True, default=None)
    material_recyclability = serializers.CharField(source="material.recyclability", read_only=True, default=None)
    depends_on_name = serializers.CharField(source="depends_on.name", read_only=True, default=None)
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = ProductComponent
        fields = [
            "id",
            "product",
            "product_code",
            "product_name",
            "name",
            "component_type",
            "part_number",
            "serial_number",
            "material",
            "material_name",
            "material_recyclability",
            "depends_on",
            "depends_on_name",
            "weight_grams",
            "health_score",
            "installed_date",
            "expected_lifespan_months",
            "replacement_cost_usd",
            "is_replaceable",
            "is_reusable",
            "is_recyclable",
            "is_hazardous",
            "is_available_in_stock",
            "replacement_count",
            "status",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ProductLifecycleEventSerializer(serializers.ModelSerializer):
    stage_display = serializers.CharField(source="get_stage_display", read_only=True)
    recorded_by_name = serializers.SerializerMethodField()
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = ProductLifecycleEvent
        fields = [
            "id",
            "product",
            "product_code",
            "product_name",
            "stage",
            "stage_display",
            "event_date",
            "title",
            "description",
            "location",
            "recorded_by",
            "recorded_by_name",
            "cost_usd",
            "metadata",
            "created_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at"]

    def get_recorded_by_name(self, obj):
        if obj.recorded_by:
            return obj.recorded_by.get_full_name().strip() or obj.recorded_by.email
        return "System"


class ProductOwnershipSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)

    class Meta:
        model = ProductOwnership
        fields = [
            "id",
            "product",
            "owner",
            "owner_name",
            "organization",
            "organization_name",
            "acquired_date",
            "released_date",
            "transfer_reason",
            "is_current",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    manufacturer_name = serializers.CharField(source="manufacturer.name", read_only=True)
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)
    owner_name = serializers.SerializerMethodField()
    lifecycle_status_display = serializers.CharField(source="get_lifecycle_status_display", read_only=True)
    current_condition_display = serializers.CharField(source="get_current_condition_display", read_only=True)
    age_months = serializers.FloatField(read_only=True)
    warranty_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "product_code",
            "name",
            "category",
            "category_name",
            "manufacturer",
            "manufacturer_name",
            "organization",
            "organization_name",
            "owner",
            "owner_name",
            "assigned_engineer",
            "model_number",
            "serial_number",
            "manufacturing_location",
            "manufacturing_date",
            "purchase_date",
            "warranty_expiry",
            "warranty_active",
            "purchase_price_usd",
            "estimated_replacement_cost_usd",
            "current_condition",
            "current_condition_display",
            "usage_intensity",
            "lifecycle_status",
            "lifecycle_status_display",
            "current_health_score",
            "remaining_useful_life_months",
            "failure_risk_level",
            "failure_probability",
            "latest_battery_health_pct",
            "age_months",
            "is_refurbished",
            "is_archived",
            "created_at",
        ]

    def get_owner_name(self, obj):
        if obj.owner:
            return obj.owner.get_full_name().strip() or obj.owner.email
        return obj.organization.name if obj.organization else "Unassigned"


class ProductDetailSerializer(ProductListSerializer):
    components = ProductComponentSerializer(many=True, read_only=True)
    lifecycle_events = ProductLifecycleEventSerializer(many=True, read_only=True)
    ownership_history = ProductOwnershipSerializer(many=True, read_only=True)
    supports_battery_health = serializers.BooleanField(source="category.supports_battery_health", read_only=True)
    expected_lifespan_months = serializers.IntegerField(source="category.expected_lifespan_months", read_only=True)
    repairability_index = serializers.DecimalField(
        source="manufacturer.repairability_index", max_digits=4, decimal_places=2, read_only=True
    )

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            "weight_kg",
            "initial_condition",
            "custom_attributes",
            "notes",
            "supports_battery_health",
            "expected_lifespan_months",
            "repairability_index",
            "components",
            "lifecycle_events",
            "ownership_history",
            "updated_at",
        ]


class ProductWriteSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "product_code",
            "name",
            "category",
            "manufacturer",
            "organization",
            "owner",
            "assigned_engineer",
            "model_number",
            "serial_number",
            "manufacturing_location",
            "manufacturing_date",
            "purchase_date",
            "warranty_expiry",
            "purchase_price_usd",
            "estimated_replacement_cost_usd",
            "weight_kg",
            "initial_condition",
            "current_condition",
            "usage_intensity",
            "lifecycle_status",
            "latest_battery_health_pct",
            "custom_attributes",
            "notes",
            "is_refurbished",
        ]
        read_only_fields = ["id"]

    def validate_serial_number(self, value: str) -> str:
        clean = value.strip().upper()
        if len(clean) < 4:
            raise serializers.ValidationError("Serial number must be at least 4 characters.")
        qs = Product.objects.filter(serial_number__iexact=clean)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A product with this serial number is already registered.")
        return clean

    def validate(self, attrs):
        mfg = attrs.get("manufacturing_date", getattr(self.instance, "manufacturing_date", None))
        pur = attrs.get("purchase_date", getattr(self.instance, "purchase_date", None))
        if mfg and pur and pur < mfg:
            raise serializers.ValidationError({"purchase_date": "Purchase date cannot precede manufacturing date."})
        return attrs

    def create(self, validated_data):
        if not validated_data.get("product_code"):
            cat = validated_data["category"]
            count = Product.objects.count() + 1
            validated_data["product_code"] = f"PLI-{cat.code}-{count:05d}"
        if not validated_data.get("estimated_replacement_cost_usd"):
            validated_data["estimated_replacement_cost_usd"] = validated_data["category"].avg_replacement_cost
        product = super().create(validated_data)
        ProductLifecycleEvent.objects.create(
            product=product,
            stage=LifecycleStage.PRODUCT_ASSEMBLY,
            event_date=product.manufacturing_date,
            title=f"Manufactured by {product.manufacturer.name}",
            description=f"Registered model {product.model_number} ({product.serial_number}).",
            location=product.manufacturing_location or product.manufacturer.facility_location or product.manufacturer.country,
            recorded_by=self.context["request"].user if "request" in self.context else None,
        )
        if product.purchase_date:
            ProductLifecycleEvent.objects.create(
                product=product,
                stage=LifecycleStage.PURCHASE,
                event_date=product.purchase_date,
                title="Product Purchased & Registered",
                location=product.organization.city if product.organization else "Customer Site",
                recorded_by=self.context["request"].user if "request" in self.context else None,
                cost_usd=product.purchase_price_usd,
            )
        return product
