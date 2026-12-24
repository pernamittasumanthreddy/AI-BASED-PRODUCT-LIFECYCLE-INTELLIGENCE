import csv
from datetime import date, datetime
import io

from django.db import transaction
from django.http import HttpResponse
import qrcode
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.accounts.models import RoleChoices
from apps.accounts.permissions import IsStaffOperatorOrReadOnly
from apps.audit.services import log_audit_event
from apps.catalog.models import Manufacturer, ProductCategory
from .models import (
    ConditionGrade,
    LifecycleStage,
    Product,
    ProductComponent,
    ProductLifecycleEvent,
    ProductOwnership,
    UsageIntensity,
)
from .serializers import (
    ProductComponentSerializer,
    ProductDetailSerializer,
    ProductLifecycleEventSerializer,
    ProductListSerializer,
    ProductOwnershipSerializer,
    ProductWriteSerializer,
)


def scope_products_for_user(qs, user):
    if user.is_superuser or user.role in (RoleChoices.SUPER_ADMIN, RoleChoices.SUSTAINABILITY_MANAGER):
        return qs
    if user.role == RoleChoices.ORG_ADMIN:
        return qs.filter(organization_id=user.organization_id) if user.organization_id else qs
    if user.role == RoleChoices.MAINTENANCE_ENGINEER:
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id)
        return qs.filter(assigned_engineer=user)
    return qs.filter(owner=user)


class ProductViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    filterset_fields = [
        "category",
        "manufacturer",
        "lifecycle_status",
        "current_condition",
        "usage_intensity",
        "failure_risk_level",
        "is_refurbished",
        "is_archived",
    ]
    search_fields = [
        "product_code",
        "name",
        "model_number",
        "serial_number",
        "manufacturer__name",
        "category__name",
    ]
    ordering_fields = [
        "created_at",
        "name",
        "manufacturing_date",
        "current_health_score",
        "remaining_useful_life_months",
        "failure_probability",
    ]

    def get_queryset(self):
        qs = Product.objects.select_related(
            "category", "manufacturer", "organization", "owner", "assigned_engineer"
        )
        if self.action == "retrieve":
            qs = qs.prefetch_related(
                "components__material",
                "components__depends_on",
                "lifecycle_events__recorded_by",
                "ownership_history__organization",
            )
        if self.request.query_params.get("include_archived") != "true":
            qs = qs.filter(is_archived=False)
        return scope_products_for_user(qs, self.request.user)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ProductDetailSerializer
        if self.action in ("create", "update", "partial_update"):
            return ProductWriteSerializer
        return ProductListSerializer

    def perform_create(self, serializer):
        extra = {}
        user = self.request.user
        if not serializer.validated_data.get("organization") and user.organization_id:
            extra["organization"] = user.organization
        if user.role == RoleChoices.CUSTOMER and not serializer.validated_data.get("owner"):
            extra["owner"] = user
        product = serializer.save(**extra)
        ProductOwnership.objects.create(
            product=product,
            owner=product.owner or user,
            owner_name=(product.owner or user).get_full_name().strip() or (product.owner or user).email,
            organization=product.organization,
            acquired_date=product.purchase_date or date.today(),
            transfer_reason="Initial registration",
            is_current=True,
        )
        # Immediately compute initial transparent health score & ML intelligence
        try:
            from apps.intelligence.services import run_full_product_intelligence
            run_full_product_intelligence(product, user=user)
        except Exception:
            pass
        log_audit_event(user, "PRODUCT_CREATED", "Product", str(product.id), product.product_code, self.request)

    def perform_update(self, serializer):
        product = serializer.save()
        log_audit_event(self.request.user, "PRODUCT_UPDATED", "Product", str(product.id), product.product_code, self.request)

    def destroy(self, request, *args, **kwargs):
        product = self.get_object()
        if request.user.role not in (RoleChoices.SUPER_ADMIN, RoleChoices.ORG_ADMIN) and product.owner_id != request.user.id:
            return Response(
                {"detail": "Only administrators or the registered owner can archive/delete this product."},
                status=status.HTTP_403_FORBIDDEN,
            )
        hard = request.query_params.get("hard") == "true" and request.user.role == RoleChoices.SUPER_ADMIN
        if hard:
            code = product.product_code
            product.delete()
            log_audit_event(request.user, "PRODUCT_DELETED", "Product", "", f"Permanently deleted {code}", request)
        else:
            product.is_archived = True
            product.save(update_fields=["is_archived"])
            log_audit_event(request.user, "PRODUCT_ARCHIVED", "Product", str(product.id), product.product_code, request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["get"])
    def warranty_alerts(self, request):
        """Return products with expired or soon-to-expire warranties."""
        from .warranty import classify_warranty_alerts
        try:
            days = int(request.query_params.get("days", 90))
        except ValueError:
            days = 90
        return Response(classify_warranty_alerts(self.get_queryset(), days_ahead=days))

    @action(detail=True, methods=["get"])
    def export_lifecycle_csv(self, request, pk=None):
        """Export a single product's lifecycle event history to CSV."""
        product = self.get_object()
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{product.product_code}-lifecycle.csv"'
        writer = csv.writer(response)
        writer.writerow(["Product Code", "Stage", "Date", "Title", "Location", "Cost (USD)", "Description"])
        for ev in product.lifecycle_events.all().order_by("event_date", "created_at"):
            writer.writerow([product.product_code, ev.get_stage_display(), ev.event_date, ev.title, ev.location, ev.cost_usd, ev.description])
        return response

    @action(detail=True, methods=["get"])
    def dependency_tree(self, request, pk=None):
        """Return hierarchical component dependency graph for a product."""
        from .dependencies import build_dependency_tree
        product = self.get_object()
        tree = build_dependency_tree(product.components.all())
        return Response({"product_code": product.product_code, "tree": tree})

    @action(detail=False, methods=["get"])
    def provenance_summary(self, request):
        """Summarize manufacturing origin by country and OEM."""
        from django.db.models import Count
        qs = self.get_queryset()
        by_country = list(qs.values("manufacturer__country").annotate(count=Count("id")).order_by("-count"))
        by_oem = list(qs.values("manufacturer__name", "manufacturer__country").annotate(count=Count("id")).order_by("-count"))
        return Response({"by_country": by_country, "by_manufacturer": by_oem})

    @action(detail=False, methods=["post"])
    def bulk_archive(self, request):
        """Safely archive multiple products (admins only)."""
        if request.user.role not in (RoleChoices.SUPER_ADMIN, RoleChoices.ORG_ADMIN) and not request.user.is_superuser:
            return Response({"detail": "Administrator permissions required."}, status=status.HTTP_403_FORBIDDEN)
        ids = request.data.get("ids", [])
        if not isinstance(ids, list) or not ids:
            return Response({"detail": "Provide a non-empty list of product IDs."}, status=status.HTTP_400_BAD_REQUEST)
        updated = self.get_queryset().filter(id__in=ids).update(is_archived=True)
        log_audit_event(request.user, "BULK_ARCHIVE", "Product", "", f"Archived {updated} products", request)
        return Response({"archived": updated})

    @action(detail=True, methods=["get"])
    def qrcode(self, request, pk=None):
        """Generate a real local QR code PNG encoding the product's identity and lifecycle summary."""
        product = self.get_object()
        payload = (
            f"PLI|{product.product_code}|{product.serial_number}|"
            f"{product.name}|{product.lifecycle_status}|H:{product.current_health_score}"
        )
        qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
        qr.add_data(payload)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#1B3B2B", back_color="#F7F3EC")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        response = HttpResponse(buf.getvalue(), content_type="image/png")
        response["Content-Disposition"] = f'inline; filename="{product.product_code}-qr.png"'
        return response

    @action(detail=False, methods=["get"])
    def export_csv(self, request):
        """Export filtered product inventory to CSV."""
        qs = self.filter_queryset(self.get_queryset())
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="products_lifecycle_export.csv"'
        writer = csv.writer(response)
        writer.writerow([
            "Product Code", "Name", "Category", "Manufacturer", "Model Number", "Serial Number",
            "Manufacturing Date", "Purchase Date", "Lifecycle Status", "Condition",
            "Health Score", "RUL (Months)", "Failure Risk", "Failure Prob", "Usage Intensity",
            "Purchase Price (USD)", "Replacement Cost (USD)",
        ])
        for p in qs:
            writer.writerow([
                p.product_code, p.name, p.category.name, p.manufacturer.name, p.model_number,
                p.serial_number, p.manufacturing_date, p.purchase_date or "",
                p.get_lifecycle_status_display(), p.get_current_condition_display(),
                p.current_health_score, p.remaining_useful_life_months, p.failure_risk_level,
                p.failure_probability, p.usage_intensity, p.purchase_price_usd, p.estimated_replacement_cost_usd,
            ])
        return response

    @action(detail=False, methods=["post"], parser_classes=[MultiPartParser, FormParser])
    def import_csv(self, request):
        """Bulk import products from a locally uploaded CSV file."""
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "Please upload a CSV file under field 'file'."}, status=status.HTTP_400_BAD_REQUEST)
        if not upload.name.lower().endswith(".csv"):
            return Response({"detail": "Only .csv files are accepted."}, status=status.HTTP_400_BAD_REQUEST)
        if upload.size > 5 * 1024 * 1024:
            return Response({"detail": "CSV file exceeds the 5 MB limit."}, status=status.HTTP_400_BAD_REQUEST)

        decoded = upload.read().decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(decoded))
        created_count = 0
        errors = []
        with transaction.atomic():
            for idx, row in enumerate(reader, start=2):
                try:
                    name = (row.get("name") or "").strip()
                    serial = (row.get("serial_number") or "").strip().upper()
                    cat_name = (row.get("category") or "").strip()
                    mfg_name = (row.get("manufacturer") or "").strip()
                    if not (name and serial and cat_name and mfg_name):
                        raise ValueError("Missing required columns (name, serial_number, category, manufacturer).")
                    if Product.objects.filter(serial_number__iexact=serial).exists():
                        raise ValueError(f"Duplicate serial number '{serial}'.")
                    category = ProductCategory.objects.filter(name__iexact=cat_name).first()
                    if not category:
                        raise ValueError(f"Unknown category '{cat_name}'.")
                    manufacturer, _ = Manufacturer.objects.get_or_create(
                        name=mfg_name, defaults={"country": (row.get("country") or "Global").strip()}
                    )
                    mfg_date_str = (row.get("manufacturing_date") or "").strip()
                    mfg_date = datetime.strptime(mfg_date_str, "%Y-%m-%d").date() if mfg_date_str else date.today()
                    pur_date_str = (row.get("purchase_date") or "").strip()
                    pur_date = datetime.strptime(pur_date_str, "%Y-%m-%d").date() if pur_date_str else None
                    code = f"PLI-{category.code}-{Product.objects.count() + 1:05d}"
                    Product.objects.create(
                        product_code=code,
                        name=name,
                        category=category,
                        manufacturer=manufacturer,
                        organization=request.user.organization,
                        owner=request.user if request.user.role == RoleChoices.CUSTOMER else None,
                        model_number=(row.get("model_number") or "STD-100").strip(),
                        serial_number=serial,
                        manufacturing_date=mfg_date,
                        purchase_date=pur_date,
                        purchase_price_usd=float(row.get("purchase_price_usd") or category.avg_replacement_cost),
                        estimated_replacement_cost_usd=float(category.avg_replacement_cost),
                        current_condition=(row.get("condition") or ConditionGrade.GOOD).upper(),
                        usage_intensity=(row.get("usage_intensity") or UsageIntensity.MODERATE).upper(),
                        lifecycle_status=(row.get("lifecycle_status") or LifecycleStage.ACTIVE_USAGE).upper(),
                    )
                    created_count += 1
                except Exception as exc:
                    errors.append({"row": idx, "error": str(exc)})

        log_audit_event(
            request.user, "BULK_CSV_IMPORT", "Product", "", f"Imported {created_count} products ({len(errors)} skipped)", request
        )
        return Response({"created": created_count, "errors": errors}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def transfer_ownership(self, request, pk=None):
        product = self.get_object()
        new_owner_name = (request.data.get("owner_name") or "").strip()
        if not new_owner_name:
            return Response({"detail": "owner_name is required."}, status=status.HTTP_400_BAD_REQUEST)
        ProductOwnership.objects.filter(product=product, is_current=True).update(
            is_current=False, released_date=date.today()
        )
        record = ProductOwnership.objects.create(
            product=product,
            owner_name=new_owner_name,
            organization=product.organization,
            acquired_date=date.today(),
            transfer_reason=request.data.get("transfer_reason", "Ownership transfer"),
            is_current=True,
        )
        ProductLifecycleEvent.objects.create(
            product=product,
            stage=LifecycleStage.REUSE,
            event_date=date.today(),
            title=f"Transferred to {new_owner_name}",
            description=record.transfer_reason,
            recorded_by=request.user,
        )
        return Response(ProductOwnershipSerializer(record).data, status=status.HTTP_201_CREATED)


class ProductComponentViewSet(viewsets.ModelViewSet):
    serializer_class = ProductComponentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "component_type", "is_hazardous", "is_recyclable", "is_reusable", "status"]
    search_fields = ["name", "part_number", "component_type", "product__product_code", "product__name"]
    ordering_fields = ["health_score", "replacement_cost_usd", "installed_date"]

    def get_queryset(self):
        return ProductComponent.objects.select_related("product", "material", "depends_on")


class ProductLifecycleEventViewSet(viewsets.ModelViewSet):
    serializer_class = ProductLifecycleEventSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["product", "stage"]
    search_fields = ["title", "description", "location", "product__product_code", "product__name"]
    ordering_fields = ["event_date", "created_at"]

    def get_queryset(self):
        return ProductLifecycleEvent.objects.select_related("product", "recorded_by")

    def perform_create(self, serializer):
        event = serializer.save(recorded_by=self.request.user)
        product = event.product
        product.lifecycle_status = event.stage
        product.save(update_fields=["lifecycle_status", "updated_at"])
        log_audit_event(
            self.request.user,
            "LIFECYCLE_EVENT_ADDED",
            "Product",
            str(product.id),
            f"{product.product_code}: {event.get_stage_display()} — {event.title}",
            self.request,
        )
