from django.db.models import Count
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsSustainabilityOrAdmin
from apps.audit.services import log_audit_event
from apps.products.models import ConditionGrade, LifecycleStage, ProductLifecycleEvent
from ml_engine.sustainability_calc import compute_sustainability_overview
from .models import RecyclingFacility, RecyclingRecord, RefurbishmentRecord, SustainabilityMetric
from .serializers import (
    RecyclingFacilitySerializer,
    RecyclingRecordSerializer,
    RefurbishmentRecordSerializer,
    SustainabilityMetricSerializer,
)


class RefurbishmentRecordViewSet(viewsets.ModelViewSet):
    serializer_class = RefurbishmentRecordSerializer
    permission_classes = [IsSustainabilityOrAdmin]
    filterset_fields = ["product", "status", "is_eligible"]
    search_fields = ["product__product_code", "product__name", "notes", "certification_grade"]
    ordering_fields = ["start_date", "estimated_cost_usd", "reuse_suitability_score"]

    def get_queryset(self):
        return RefurbishmentRecord.objects.select_related("product__category", "managed_by")

    def perform_create(self, serializer):
        rec = serializer.save(managed_by=self.request.user)
        product = rec.product
        if rec.status in ("COMPLETED", "REUSED"):
            product.is_refurbished = True
            product.lifecycle_status = (
                LifecycleStage.REUSE if rec.status == "REUSED" else LifecycleStage.REFURBISHMENT
            )
            product.current_condition = ConditionGrade.GOOD
            if rec.post_refurb_health_score:
                product.current_health_score = rec.post_refurb_health_score
            product.save(update_fields=["is_refurbished", "lifecycle_status", "current_condition", "current_health_score"])
            ProductLifecycleEvent.objects.create(
                product=product,
                stage=product.lifecycle_status,
                event_date=rec.completed_date or rec.start_date,
                title=f"Refurbished ({rec.certification_grade})",
                description=rec.notes or f"Estimated lifespan gain: +{rec.predicted_lifespan_gain_months} months.",
                recorded_by=self.request.user,
                cost_usd=rec.actual_cost_usd or rec.estimated_cost_usd,
            )
        log_audit_event(
            self.request.user, "REFURBISHMENT_CREATED", "RefurbishmentRecord", str(rec.id),
            f"{product.product_code}: {rec.status}", self.request,
        )


class RecyclingFacilityViewSet(viewsets.ModelViewSet):
    serializer_class = RecyclingFacilitySerializer
    permission_classes = [IsSustainabilityOrAdmin]
    filterset_fields = ["accepts_hazardous", "accepts_batteries", "is_active", "country"]
    search_fields = ["name", "city", "country", "certification"]

    def get_queryset(self):
        return RecyclingFacility.objects.annotate(record_count=Count("recycling_records", distinct=True))


class RecyclingRecordViewSet(viewsets.ModelViewSet):
    serializer_class = RecyclingRecordSerializer
    permission_classes = [IsSustainabilityOrAdmin]
    filterset_fields = ["product", "facility", "disposition_type", "contains_hazardous_materials"]
    search_fields = ["product__product_code", "product__name", "certificate_reference"]
    ordering_fields = ["processed_date", "recovered_material_kg", "estimated_co2_saved_kg"]

    def get_queryset(self):
        return RecyclingRecord.objects.select_related("product", "facility", "processed_by")

    @action(detail=False, methods=["get"])
    def hazardous_audit(self, request):
        qs = self.get_queryset().filter(contains_hazardous_materials=True)
        verified = qs.filter(hazardous_handling_verified=True).count()
        unverified = qs.filter(hazardous_handling_verified=False).count()
        return Response({
            "total_hazardous_records": qs.count(),
            "verified_count": verified,
            "unverified_count": unverified,
            "compliance_rate_pct": round((verified / qs.count() * 100.0) if qs.count() else 100.0, 1),
        })

    def perform_create(self, serializer):
        rec = serializer.save(processed_by=self.request.user)
        product = rec.product
        target_stage = (
            LifecycleStage.FINAL_DISPOSAL
            if rec.disposition_type == "CONTROLLED_DISPOSAL"
            else LifecycleStage.RECYCLING
        )
        product.lifecycle_status = target_stage
        product.save(update_fields=["lifecycle_status", "updated_at"])
        ProductLifecycleEvent.objects.create(
            product=product,
            stage=target_stage,
            event_date=rec.processed_date,
            title=f"Processed at {rec.facility.name}",
            description=f"{rec.get_disposition_type_display()} — recovered {rec.recovered_material_kg} kg material.",
            location=f"{rec.facility.city}, {rec.facility.country}",
            recorded_by=self.request.user,
        )
        log_audit_event(
            self.request.user, "RECYCLING_RECORDED", "RecyclingRecord", str(rec.id),
            f"{product.product_code} processed at {rec.facility.name}", self.request,
        )


class SustainabilityMetricViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SustainabilityMetricSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = SustainabilityMetric.objects.all()

    @action(detail=False, methods=["get"])
    def overview(self, request):
        return Response(compute_sustainability_overview())
