from datetime import date, timedelta
from django.db.models import Avg, Count, Sum
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsMaintenanceOrAdmin
from apps.audit.services import log_audit_event
from apps.products.models import LifecycleStage, ProductLifecycleEvent
from .models import (
    ComponentReplacement,
    InspectionRecord,
    MaintenanceRecord,
    RepairRecord,
    UsageRecord,
)
from .serializers import (
    ComponentReplacementSerializer,
    InspectionRecordSerializer,
    MaintenanceRecordSerializer,
    RepairRecordSerializer,
    UsageRecordSerializer,
)


def _refresh_intelligence(product, user):
    try:
        from apps.intelligence.services import run_full_product_intelligence
        run_full_product_intelligence(product, user=user)
    except Exception:
        pass


class UsageRecordViewSet(viewsets.ModelViewSet):
    serializer_class = UsageRecordSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "usage_intensity", "performance_condition"]
    ordering_fields = ["recorded_date", "daily_usage_hours"]

    def get_queryset(self):
        return UsageRecord.objects.select_related("product", "recorded_by")

    def perform_create(self, serializer):
        record = serializer.save(recorded_by=self.request.user)
        product = record.product
        product.usage_intensity = record.usage_intensity
        if record.battery_health_pct is not None:
            product.latest_battery_health_pct = record.battery_health_pct
        product.save(update_fields=["usage_intensity", "latest_battery_health_pct", "updated_at"])
        _refresh_intelligence(product, self.request.user)
        log_audit_event(
            self.request.user, "USAGE_RECORDED", "Product", str(product.id),
            f"{product.product_code}: {record.daily_usage_hours}h/day", self.request,
        )


class MaintenanceRecordViewSet(viewsets.ModelViewSet):
    serializer_class = MaintenanceRecordSerializer
    permission_classes = [IsMaintenanceOrAdmin]
    filterset_fields = ["product", "status", "priority", "maintenance_type", "assigned_engineer"]
    search_fields = ["title", "description", "product__product_code", "product__name"]
    ordering_fields = ["scheduled_date", "priority", "cost_usd", "status"]

    def get_queryset(self):
        return MaintenanceRecord.objects.select_related("product", "assigned_engineer")

    @action(detail=False, methods=["get"])
    def reminders(self, request):
        try:
            days = max(1, min(180, int(request.query_params.get("days", 30))))
        except ValueError:
            days = 30
        today = date.today()
        qs = self.get_queryset().filter(scheduled_date__gte=today, scheduled_date__lte=today + timedelta(days=days), status="SCHEDULED")
        return Response({"window_days": days, "count": qs.count(), "results": self.get_serializer(qs[:50], many=True).data})

    @action(detail=False, methods=["get"])
    def effectiveness(self, request):
        completed = list(self.get_queryset().filter(status="COMPLETED"))
        deltas = [float(m.health_after) - float(m.health_before) for m in completed if m.health_before is not None and m.health_after is not None]
        total_cost = sum(float(m.cost_usd) for m in completed)
        total_downtime = sum(float(m.downtime_hours) for m in completed)
        return Response({
            "completed_count": len(completed),
            "avg_health_gain": round(sum(deltas) / len(deltas), 2) if deltas else 0.0,
            "total_cost_usd": round(total_cost, 2),
            "total_downtime_hours": round(total_downtime, 2),
        })

    @action(detail=False, methods=["get"])
    def overdue(self, request):
        qs = self.get_queryset().filter(scheduled_date__lt=date.today(), status__in=["SCHEDULED", "IN_PROGRESS", "OVERDUE"])
        return Response({"count": qs.count(), "results": self.get_serializer(qs[:50], many=True).data})

    def perform_create(self, serializer):
        rec = serializer.save()
        product = rec.product
        if rec.status == "COMPLETED":
            ProductLifecycleEvent.objects.create(
                product=product,
                stage=LifecycleStage.MAINTENANCE,
                event_date=rec.completed_date or rec.scheduled_date,
                title=f"Maintenance: {rec.title}",
                description=rec.outcome_notes or rec.description,
                recorded_by=self.request.user,
                cost_usd=rec.cost_usd,
            )
            _refresh_intelligence(product, self.request.user)
        log_audit_event(
            self.request.user, "MAINTENANCE_CREATED", "MaintenanceRecord", str(rec.id),
            f"{product.product_code}: {rec.title}", self.request,
        )

    def perform_update(self, serializer):
        prev_status = self.get_object().status
        rec = serializer.save()
        if prev_status != "COMPLETED" and rec.status == "COMPLETED":
            ProductLifecycleEvent.objects.create(
                product=rec.product,
                stage=LifecycleStage.MAINTENANCE,
                event_date=rec.completed_date or rec.scheduled_date,
                title=f"Completed Maintenance: {rec.title}",
                description=rec.outcome_notes or rec.description,
                recorded_by=self.request.user,
                cost_usd=rec.cost_usd,
            )
            _refresh_intelligence(rec.product, self.request.user)


class RepairRecordViewSet(viewsets.ModelViewSet):
    serializer_class = RepairRecordSerializer
    permission_classes = [IsMaintenanceOrAdmin]
    filterset_fields = ["product", "severity", "was_successful", "warranty_covered"]
    search_fields = ["fault_summary", "root_cause", "product__product_code", "product__name"]
    ordering_fields = ["repair_date", "repair_cost_usd", "downtime_hours"]

    def get_queryset(self):
        return RepairRecord.objects.select_related("product", "engineer")

    @action(detail=False, methods=["get"])
    def downtime_summary(self, request):
        qs = self.get_queryset()
        agg = qs.aggregate(total=Sum("downtime_hours"), avg=Avg("downtime_hours"), count=Count("id"))
        ok = qs.filter(was_successful=True).count()
        total = agg["count"] or 0
        return Response({
            "total_repairs": total,
            "total_downtime_hours": round(float(agg["total"] or 0), 2),
            "avg_downtime_hours": round(float(agg["avg"] or 0), 2),
            "success_rate_pct": round((ok / total * 100.0) if total else 100.0, 1),
        })

    @action(detail=False, methods=["get"])
    def cost_summary(self, request):
        qs = self.get_queryset()
        by_sev = list(qs.values("severity").annotate(count=Count("id"), total_cost=Sum("repair_cost_usd")).order_by("-total_cost"))
        warranty = qs.filter(warranty_covered=True).aggregate(count=Count("id"), total=Sum("repair_cost_usd"))
        total = qs.aggregate(total=Sum("repair_cost_usd"), count=Count("id"))
        return Response({
            "total_repairs": total["count"] or 0,
            "total_cost_usd": round(float(total["total"] or 0), 2),
            "warranty_covered_count": warranty["count"] or 0,
            "by_severity": [{"severity": x["severity"], "count": x["count"], "total_cost_usd": round(float(x["total_cost"] or 0), 2)} for x in by_sev],
        })

    def perform_create(self, serializer):
        rec = serializer.save(engineer=self.request.user)
        product = rec.product
        ProductLifecycleEvent.objects.create(
            product=product,
            stage=LifecycleStage.REPAIR,
            event_date=rec.repair_date,
            title=f"Repair ({rec.severity}): {rec.fault_summary}",
            description=rec.action_taken,
            recorded_by=self.request.user,
            cost_usd=rec.repair_cost_usd,
        )
        _refresh_intelligence(product, self.request.user)
        log_audit_event(
            self.request.user, "REPAIR_RECORDED", "RepairRecord", str(rec.id),
            f"{product.product_code}: {rec.fault_summary}", self.request,
        )


class InspectionRecordViewSet(viewsets.ModelViewSet):
    serializer_class = InspectionRecordSerializer
    permission_classes = [IsMaintenanceOrAdmin]
    filterset_fields = ["product", "overall_condition", "safety_passed", "component_replacement_needed"]
    search_fields = ["findings", "recommended_action", "product__product_code", "product__name"]
    ordering_fields = ["inspection_date"]

    def get_queryset(self):
        return InspectionRecord.objects.select_related("product", "inspector")

    def perform_create(self, serializer):
        rec = serializer.save(inspector=self.request.user)
        product = rec.product
        product.current_condition = rec.overall_condition
        product.save(update_fields=["current_condition", "updated_at"])
        _refresh_intelligence(product, self.request.user)


class ComponentReplacementViewSet(viewsets.ModelViewSet):
    serializer_class = ComponentReplacementSerializer
    permission_classes = [IsMaintenanceOrAdmin]
    filterset_fields = ["product", "old_part_disposition"]
    ordering_fields = ["replacement_date", "cost_usd"]

    def get_queryset(self):
        return ComponentReplacement.objects.select_related("product", "component", "performed_by")

    def perform_create(self, serializer):
        rec = serializer.save(performed_by=self.request.user)
        if rec.component:
            rec.component.replacement_count += 1
            rec.component.health_score = 96.0
            rec.component.installed_date = rec.replacement_date
            rec.component.status = "ACTIVE"
            rec.component.save(update_fields=["replacement_count", "health_score", "installed_date", "status"])
        _refresh_intelligence(rec.product, self.request.user)
