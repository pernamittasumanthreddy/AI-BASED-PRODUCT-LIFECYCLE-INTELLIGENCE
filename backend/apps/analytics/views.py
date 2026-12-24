from django.conf import settings
from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import Organization, RoleChoices, User
from apps.audit.services import log_audit_event
from apps.circularity.models import RecyclingRecord, RefurbishmentRecord
from apps.intelligence.models import MLModelVersion, Recommendation
from apps.operations.models import InspectionRecord, MaintenanceRecord, RepairRecord
from apps.products.models import ConditionGrade, LifecycleStage, Product, ProductLifecycleEvent
from ml_engine.predictor import load_training_summary
from ml_engine.sustainability_calc import compute_sustainability_overview
from .models import Report
from .report_generator import build_report_bytes


class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = [
            "id", "title", "report_type", "file_format", "generated_by",
            "generated_by_name", "file_path", "record_count", "parameters", "created_at",
        ]

    def get_generated_by_name(self, obj):
        return (obj.generated_by.get_full_name().strip() or obj.generated_by.email) if obj.generated_by else "System"


def _common_distributions(products_qs):
    lifecycle_dist = [
        {"stage": item["lifecycle_status"], "label": dict(LifecycleStage.choices).get(item["lifecycle_status"], item["lifecycle_status"]), "count": item["count"]}
        for item in products_qs.values("lifecycle_status").annotate(count=Count("id")).order_by("-count")
    ]
    health_dist = [
        {"grade": item["current_condition"], "count": item["count"]}
        for item in products_qs.values("current_condition").annotate(count=Count("id"))
    ]
    risk_dist = [
        {"risk": item["failure_risk_level"], "count": item["count"]}
        for item in products_qs.values("failure_risk_level").annotate(count=Count("id"))
    ]
    category_perf = [
        {
            "category": item["category__name"],
            "count": item["count"],
            "avg_health": round(float(item["avg_health"] or 0), 1),
            "avg_rul": round(float(item["avg_rul"] or 0), 1),
        }
        for item in products_qs.values("category__name").annotate(
            count=Count("id"),
            avg_health=Avg("current_health_score"),
            avg_rul=Avg("remaining_useful_life_months"),
        ).order_by("-count")
    ]
    rec_dist = [
        {"action": item["action_label"], "count": item["count"]}
        for item in Recommendation.objects.filter(status="ACTIVE").values("action_label").annotate(count=Count("id")).order_by("-count")
    ]
    monthly_events = [
        {"month": item["month"].strftime("%Y-%m") if item["month"] else "Unknown", "events": item["count"]}
        for item in ProductLifecycleEvent.objects.annotate(month=TruncMonth("event_date"))
        .values("month")
        .annotate(count=Count("id"))
        .order_by("month")
    ][-12:]
    return lifecycle_dist, health_dist, risk_dist, category_perf, rec_dist, monthly_events


class PublicOverviewView(APIView):
    """Non-sensitive aggregate counts powering the landing page live counters."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        products = Product.objects.filter(is_archived=False)
        sustainability = compute_sustainability_overview()
        ml_summary = load_training_summary(settings.ML_MODELS_DIR)
        best_r2 = None
        best_f1 = None
        if ml_summary:
            br = ml_summary.get("best_regressor")
            bc = ml_summary.get("best_classifier")
            if br:
                best_r2 = ml_summary["regressors"][br]["metrics"]["r2"]
            if bc:
                best_f1 = ml_summary["classifiers"][bc]["metrics"]["f1_score"]
        return Response(
            {
                "total_products": products.count(),
                "total_events": ProductLifecycleEvent.objects.count(),
                "refurbished_and_reused": sustainability["products_refurbished"] + sustainability["products_reused"],
                "circular_recovery_rate_pct": sustainability["circular_recovery_rate_pct"],
                "estimated_co2_saved_kg": sustainability["estimated_co2_saved_kg"],
                "trained_models_count": MLModelVersion.objects.count(),
                "best_regressor_r2": best_r2,
                "best_classifier_f1": best_f1,
            }
        )


class DashboardView(APIView):
    """Returns distinct role-tailored dashboard datasets for all 5 user roles."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        role = RoleChoices.SUPER_ADMIN if user.is_superuser else user.role
        all_products = Product.objects.filter(is_archived=False).select_related("category", "manufacturer", "organization")

        if role == RoleChoices.CUSTOMER:
            my_products = all_products.filter(owner=user)
            if not my_products.exists():
                sample_ids = list(all_products.values_list("id", flat=True)[:6])
                my_products = all_products.filter(id__in=sample_ids)
            recs = Recommendation.objects.filter(product__in=my_products, status="ACTIVE").select_related("product")
            return Response(
                {
                    "role": role,
                    "kpis": {
                        "my_products_count": my_products.count(),
                        "avg_health": round(float(my_products.aggregate(v=Avg("current_health_score"))["v"] or 0), 1),
                        "avg_rul_months": round(float(my_products.aggregate(v=Avg("remaining_useful_life_months"))["v"] or 0), 1),
                        "attention_needed": my_products.filter(failure_risk_level__in=["HIGH", "CRITICAL"]).count(),
                    },
                    "products": [
                        {
                            "id": str(p.id),
                            "product_code": p.product_code,
                            "name": p.name,
                            "category": p.category.name,
                            "health_score": float(p.current_health_score),
                            "condition": p.current_condition,
                            "rul_months": float(p.remaining_useful_life_months),
                            "risk_level": p.failure_risk_level,
                            "stage": p.get_lifecycle_status_display(),
                            "warranty_active": p.warranty_active,
                            "battery_health": float(p.latest_battery_health_pct) if p.latest_battery_health_pct is not None else None,
                        }
                        for p in my_products[:12]
                    ],
                    "recommendations": [
                        {
                            "id": str(r.id),
                            "product_id": str(r.product_id),
                            "product_name": r.product.name,
                            "action_label": r.action_label,
                            "repair_cost_usd": float(r.repair_cost_usd),
                            "replacement_cost_usd": float(r.replacement_cost_usd),
                            "reason": r.reasons[0] if r.reasons else "",
                        }
                        for r in recs[:6]
                    ],
                    "maintenance_history": [
                        {
                            "id": str(m.id),
                            "product_name": m.product.name,
                            "title": m.title,
                            "status": m.status,
                            "scheduled_date": str(m.scheduled_date),
                            "cost_usd": float(m.cost_usd),
                        }
                        for m in MaintenanceRecord.objects.filter(product__in=my_products).select_related("product")[:8]
                    ],
                }
            )

        if role == RoleChoices.MAINTENANCE_ENGINEER:
            maint_qs = MaintenanceRecord.objects.select_related("product", "assigned_engineer")
            repairs_qs = RepairRecord.objects.select_related("product", "engineer")
            insp_qs = InspectionRecord.objects.select_related("product", "inspector")
            critical_products = all_products.filter(failure_risk_level__in=["HIGH", "CRITICAL"]).order_by("-failure_probability")
            total_repairs = repairs_qs.count()
            successful_repairs = repairs_qs.filter(was_successful=True).count()
            return Response(
                {
                    "role": role,
                    "kpis": {
                        "pending_repairs": maint_qs.filter(status__in=["SCHEDULED", "IN_PROGRESS", "OVERDUE"]).count(),
                        "critical_products": critical_products.count(),
                        "inspections_completed": insp_qs.count(),
                        "repair_success_rate_pct": round((successful_repairs / total_repairs * 100) if total_repairs else 100.0, 1),
                        "avg_downtime_hours": round(float(repairs_qs.aggregate(v=Avg("downtime_hours"))["v"] or 0), 1),
                    },
                    "critical_queue": [
                        {
                            "id": str(p.id),
                            "product_code": p.product_code,
                            "name": p.name,
                            "category": p.category.name,
                            "health_score": float(p.current_health_score),
                            "risk_level": p.failure_risk_level,
                            "failure_probability": float(p.failure_probability),
                            "rul_months": float(p.remaining_useful_life_months),
                        }
                        for p in critical_products[:10]
                    ],
                    "work_orders": [
                        {
                            "id": str(m.id),
                            "product_id": str(m.product_id),
                            "product_code": m.product.product_code,
                            "title": m.title,
                            "priority": m.priority,
                            "status": m.status,
                            "scheduled_date": str(m.scheduled_date),
                            "type": m.maintenance_type,
                            "engineer": m.assigned_engineer.get_full_name() if m.assigned_engineer else "Unassigned",
                        }
                        for m in maint_qs.order_by("scheduled_date")[:12]
                    ],
                    "repair_trend": [
                        {
                            "month": item["month"].strftime("%Y-%m"),
                            "count": item["count"],
                            "cost": round(float(item["cost"] or 0), 0),
                        }
                        for item in repairs_qs.annotate(month=TruncMonth("repair_date"))
                        .values("month")
                        .annotate(count=Count("id"), cost=Sum("repair_cost_usd"))
                        .order_by("month")
                    ][-8:],
                    "priority_breakdown": [
                        {"priority": item["priority"], "count": item["count"]}
                        for item in maint_qs.values("priority").annotate(count=Count("id"))
                    ],
                }
            )

        if role == RoleChoices.SUSTAINABILITY_MANAGER:
            ov = compute_sustainability_overview()
            refurbs = RefurbishmentRecord.objects.select_related("product__category")[:10]
            recycles = RecyclingRecord.objects.select_related("product", "facility")[:10]
            return Response(
                {
                    "role": role,
                    "overview": ov,
                    "disposition_chart": [
                        {"name": "Reused", "value": ov["products_reused"]},
                        {"name": "Refurbished", "value": ov["products_refurbished"]},
                        {"name": "Recycled", "value": ov["products_recycled"]},
                        {"name": "Controlled Disposal", "value": ov["products_disposed"]},
                    ],
                    "recent_refurbishments": [
                        {
                            "id": str(r.id),
                            "product_code": r.product.product_code,
                            "product_name": r.product.name,
                            "status": r.status,
                            "grade": r.certification_grade,
                            "lifespan_gain": float(r.predicted_lifespan_gain_months),
                            "reuse_score": float(r.reuse_suitability_score),
                        }
                        for r in refurbs
                    ],
                    "recent_recycling": [
                        {
                            "id": str(r.id),
                            "product_code": r.product.product_code,
                            "facility": r.facility.name,
                            "disposition": r.get_disposition_type_display(),
                            "recovered_kg": float(r.recovered_material_kg),
                            "co2_saved_kg": float(r.estimated_co2_saved_kg),
                            "hazardous": r.contains_hazardous_materials,
                        }
                        for r in recycles
                    ],
                    "facility_recovery": [
                        {
                            "facility": item["facility__name"],
                            "recovered_kg": round(float(item["kg"] or 0), 2),
                            "records": item["count"],
                        }
                        for item in RecyclingRecord.objects.values("facility__name").annotate(
                            kg=Sum("recovered_material_kg"), count=Count("id")
                        )
                    ],
                }
            )

        # SUPER_ADMIN and ORG_ADMIN
        scoped = all_products
        if role == RoleChoices.ORG_ADMIN and user.organization_id:
            scoped = all_products.filter(organization_id=user.organization_id)

        lifecycle_dist, health_dist, risk_dist, category_perf, rec_dist, monthly_events = _common_distributions(scoped)
        total_maint_cost = float(MaintenanceRecord.objects.aggregate(s=Sum("cost_usd"))["s"] or 0)
        total_repair_cost = float(RepairRecord.objects.aggregate(s=Sum("repair_cost_usd"))["s"] or 0)
        sustainability = compute_sustainability_overview()

        high_risk = [
            {
                "id": str(p.id),
                "product_code": p.product_code,
                "name": p.name,
                "category": p.category.name,
                "health_score": float(p.current_health_score),
                "rul_months": float(p.remaining_useful_life_months),
                "risk_level": p.failure_risk_level,
                "failure_probability": float(p.failure_probability),
            }
            for p in scoped.filter(failure_risk_level__in=["HIGH", "CRITICAL"]).order_by("-failure_probability")[:8]
        ]

        return Response(
            {
                "role": role,
                "kpis": {
                    "total_products": scoped.count(),
                    "avg_health_score": round(float(scoped.aggregate(v=Avg("current_health_score"))["v"] or 0), 1),
                    "avg_rul_months": round(float(scoped.aggregate(v=Avg("remaining_useful_life_months"))["v"] or 0), 1),
                    "high_risk_count": scoped.filter(failure_risk_level__in=["HIGH", "CRITICAL"]).count(),
                    "open_maintenance": MaintenanceRecord.objects.filter(status__in=["SCHEDULED", "IN_PROGRESS", "OVERDUE"]).count(),
                    "total_service_spend_usd": round(total_maint_cost + total_repair_cost, 2),
                    "circular_recovery_rate_pct": sustainability["circular_recovery_rate_pct"],
                    "organizations_count": Organization.objects.count(),
                    "users_count": User.objects.count(),
                    "estimated_co2_saved_kg": sustainability["estimated_co2_saved_kg"],
                },
                "lifecycle_distribution": lifecycle_dist,
                "health_distribution": health_dist,
                "risk_distribution": risk_dist,
                "category_performance": category_perf,
                "recommendation_breakdown": rec_dist,
                "monthly_lifecycle_trends": monthly_events,
                "high_risk_products": high_risk,
                "sustainability": sustainability,
            }
        )


class CategoryMatrixView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from django.db.models import Q
        rows = []
        qs = Product.objects.filter(is_archived=False).values("category__name").annotate(
            total=Count("id"),
            high_risk=Count("id", filter=Q(failure_risk_level__in=["HIGH", "CRITICAL"])),
            avg_health=Avg("current_health_score"),
            avg_rul=Avg("remaining_useful_life_months"),
        ).order_by("-total")
        for item in qs:
            tot = item["total"] or 1
            rows.append({
                "category": item["category__name"],
                "total": item["total"],
                "high_risk": item["high_risk"],
                "high_risk_pct": round(item["high_risk"] / tot * 100.0, 1),
                "avg_health": round(float(item["avg_health"] or 0), 1),
                "avg_rul": round(float(item["avg_rul"] or 0), 1),
            })
        return Response({"results": rows})


class FullAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        products = Product.objects.filter(is_archived=False).select_related("category")
        lifecycle_dist, health_dist, risk_dist, category_perf, rec_dist, monthly_events = _common_distributions(products)
        recs = Recommendation.objects.filter(status="ACTIVE")
        repair_vs_replace = [
            {
                "category": item["product__category__name"],
                "avg_repair": round(float(item["avg_repair"] or 0), 0),
                "avg_replace": round(float(item["avg_replace"] or 0), 0),
            }
            for item in recs.values("product__category__name").annotate(
                avg_repair=Avg("repair_cost_usd"), avg_replace=Avg("replacement_cost_usd")
            )
        ]
        return Response(
            {
                "lifecycle_distribution": lifecycle_dist,
                "health_distribution": health_dist,
                "risk_distribution": risk_dist,
                "category_performance": category_perf,
                "recommendation_breakdown": rec_dist,
                "monthly_lifecycle_trends": monthly_events,
                "repair_vs_replace": repair_vs_replace,
                "sustainability": compute_sustainability_overview(),
            }
        )


class ReportViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Report.objects.select_related("generated_by")

    @action(detail=False, methods=["post"])
    def generate(self, request):
        report_type = request.data.get("report_type", "LIFECYCLE_SUMMARY")
        file_format = request.data.get("file_format", "PDF").upper()
        if file_format not in ("PDF", "CSV"):
            return Response({"detail": "file_format must be PDF or CSV."}, status=status.HTTP_400_BAD_REQUEST)

        content, filename, count = build_report_bytes(report_type, file_format)
        report = Report.objects.create(
            title=dict(Report.REPORT_TYPES).get(report_type, report_type),
            report_type=report_type,
            file_format=file_format,
            generated_by=request.user,
            file_path=filename,
            record_count=count,
        )
        log_audit_event(
            request.user, "REPORT_GENERATED", "Report", str(report.id), f"{report.title} ({file_format})", request
        )
        mime = "application/pdf" if file_format == "PDF" else "text/csv"
        resp = HttpResponse(content, content_type=mime)
        resp["Content-Disposition"] = f'attachment; filename="{filename}"'
        resp["X-Report-Id"] = str(report.id)
        return resp
