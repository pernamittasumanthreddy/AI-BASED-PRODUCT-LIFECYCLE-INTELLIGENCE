from django.conf import settings
from django.db import connection
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminUserRole, IsSuperAdmin
from .models import AuditLog, Notification, SystemSetting
from .serializers import AuditLogSerializer, NotificationSerializer, SystemSettingSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminUserRole]
    filterset_fields = ["action", "entity_type"]
    search_fields = ["summary", "entity_id", "actor__email"]
    ordering_fields = ["created_at", "action"]

    def get_queryset(self):
        return AuditLog.objects.select_related("actor")

    @action(detail=False, methods=["get"])
    def export_csv(self, request):
        import csv
        from django.http import HttpResponse
        from config.sanitizers import sanitize_csv_row
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="audit_logs.csv"'
        writer = csv.writer(resp)
        writer.writerow(["Timestamp", "Actor", "Action", "Entity", "Entity ID", "Summary"])
        for log in self.filter_queryset(self.get_queryset())[:500]:
            writer.writerow(sanitize_csv_row([log.created_at.isoformat(), log.actor.email if log.actor else "System", log.action, log.entity_type, log.entity_id, log.summary]))
        return resp


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "patch", "delete", "post"]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({"updated": updated})

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        return Response({"unread": self.get_queryset().filter(is_read=False).count()})


class SystemSettingViewSet(viewsets.ModelViewSet):
    serializer_class = SystemSettingSerializer
    permission_classes = [IsSuperAdmin]
    queryset = SystemSetting.objects.all()


class DiagnosticsView(APIView):
    permission_classes = [IsAdminUserRole]

    def get(self, request):
        from apps.accounts.models import User
        from apps.products.models import Product
        from apps.intelligence.models import MLModelVersion
        return Response({
            "database_engine": settings.ACTIVE_DB_BACKEND,
            "offline_only": True,
            "external_apis": False,
            "users_count": User.objects.count(),
            "products_count": Product.objects.count(),
            "ml_models_registered": MLModelVersion.objects.count(),
            "audit_events_count": AuditLog.objects.count(),
        })


class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False
        return Response(
            {
                "status": "ok" if db_ok else "degraded",
                "service": "AI-Based Product Lifecycle Intelligence API",
                "offline_ready": True,
                "external_apis": False,
                "database_engine": settings.ACTIVE_DB_BACKEND,
                "database_connected": db_ok,
            }
        )
