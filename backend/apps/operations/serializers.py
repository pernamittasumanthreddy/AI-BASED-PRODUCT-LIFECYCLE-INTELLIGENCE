from rest_framework import serializers
from .models import (
    ComponentReplacement,
    InspectionRecord,
    MaintenanceRecord,
    RepairRecord,
    UsageRecord,
)


class UsageRecordSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    recorded_by_name = serializers.SerializerMethodField()

    class Meta:
        model = UsageRecord
        fields = [
            "id", "product", "product_code", "product_name", "recorded_by", "recorded_by_name",
            "recorded_date", "daily_usage_hours", "operating_cycles", "usage_intensity",
            "avg_temperature_c", "battery_health_pct", "performance_condition",
            "physical_condition", "reported_issues", "created_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at"]

    def get_recorded_by_name(self, obj):
        return (obj.recorded_by.get_full_name().strip() or obj.recorded_by.email) if obj.recorded_by else "System"


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    engineer_name = serializers.SerializerMethodField()
    health_delta = serializers.FloatField(read_only=True)

    class Meta:
        model = MaintenanceRecord
        fields = [
            "id", "product", "product_code", "product_name", "assigned_engineer", "engineer_name",
            "maintenance_type", "title", "description", "priority", "status",
            "scheduled_date", "completed_date", "reminder_date", "cost_usd", "downtime_hours",
            "health_before", "health_after", "health_delta", "outcome_notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_engineer_name(self, obj):
        return (obj.assigned_engineer.get_full_name().strip() or obj.assigned_engineer.email) if obj.assigned_engineer else "Unassigned"


class RepairRecordSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    engineer_name = serializers.SerializerMethodField()

    class Meta:
        model = RepairRecord
        fields = [
            "id", "product", "product_code", "product_name", "engineer", "engineer_name",
            "repair_date", "fault_summary", "root_cause", "action_taken", "severity",
            "repair_cost_usd", "labor_hours", "downtime_hours", "was_successful",
            "warranty_covered", "created_at",
        ]
        read_only_fields = ["id", "engineer", "created_at"]

    def get_engineer_name(self, obj):
        return (obj.engineer.get_full_name().strip() or obj.engineer.email) if obj.engineer else "System"


class InspectionRecordSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    inspector_name = serializers.SerializerMethodField()

    class Meta:
        model = InspectionRecord
        fields = [
            "id", "product", "product_code", "product_name", "inspector", "inspector_name",
            "inspection_date", "overall_condition", "structural_score", "electrical_score",
            "thermal_score", "safety_passed", "recommended_action",
            "component_replacement_needed", "findings", "created_at",
        ]
        read_only_fields = ["id", "inspector", "created_at"]

    def get_inspector_name(self, obj):
        return (obj.inspector.get_full_name().strip() or obj.inspector.email) if obj.inspector else "System"


class ComponentReplacementSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    performed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ComponentReplacement
        fields = [
            "id", "product", "product_code", "component", "component_name", "performed_by",
            "performed_by_name", "replacement_date", "old_part_serial", "new_part_serial",
            "cost_usd", "reason", "old_part_disposition", "created_at",
        ]
        read_only_fields = ["id", "performed_by", "created_at"]

    def get_performed_by_name(self, obj):
        return (obj.performed_by.get_full_name().strip() or obj.performed_by.email) if obj.performed_by else "System"
