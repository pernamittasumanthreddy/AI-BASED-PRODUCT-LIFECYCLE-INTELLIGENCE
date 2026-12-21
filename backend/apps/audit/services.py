"""Reusable audit logging and notification helpers."""
from .models import AuditLog, Notification


def _client_ip(request):
    if not request:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_audit_event(
    actor,
    action: str,
    entity_type: str,
    entity_id: str = "",
    summary: str = "",
    request=None,
    metadata: dict | None = None,
):
    return AuditLog.objects.create(
        actor=actor if actor and getattr(actor, "is_authenticated", False) else None,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
        summary=summary,
        ip_address=_client_ip(request),
        metadata=metadata or {},
    )


def create_notification(
    recipient,
    title: str,
    message: str,
    severity: str = "info",
    category: str = "system",
    link: str = "",
):
    return Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        severity=severity,
        category=category,
        link=link,
    )
