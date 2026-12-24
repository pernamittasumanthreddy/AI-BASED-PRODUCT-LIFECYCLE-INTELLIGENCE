from django.db.models import Count
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import log_audit_event
from .models import Organization, RoleChoices, User
from .permissions import IsAdminUserRole, IsSuperAdmin
from .serializers import (
    LoginSerializer,
    OrganizationSerializer,
    RegisterSerializer,
    UserAdminCreateSerializer,
    UserSerializer,
)


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        log_audit_event(user, "USER_REGISTERED", "User", str(user.id), f"Registered account {user.email}", request)
        return Response(
            {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user_data = serializer.validated_data["user"]
        user = User.objects.filter(id=user_data["id"]).first()
        if user:
            log_audit_event(user, "USER_LOGIN", "User", str(user.id), f"Signed in as {user.role}", request)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        current = request.data.get("current_password", "")
        new_password = request.data.get("new_password", "")
        if not request.user.check_password(current):
            return Response({"detail": "Current password is incorrect."}, status=status.HTTP_400_BAD_REQUEST)
        if len(new_password) < 8:
            return Response({"detail": "New password must be at least 8 characters."}, status=status.HTTP_400_BAD_REQUEST)
        request.user.set_password(new_password)
        request.user.save(update_fields=["password"])
        log_audit_event(request.user, "PASSWORD_CHANGED", "User", str(request.user.id), "User updated password", request)
        return Response({"detail": "Password updated successfully."})


class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["is_active", "country", "industry"]
    search_fields = ["name", "industry", "city", "country"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        qs = Organization.objects.annotate(
            member_count=Count("members", distinct=True),
            product_count=Count("products", distinct=True),
        )
        if self.request.user.role == RoleChoices.SUPER_ADMIN or self.request.user.is_superuser:
            return qs
        if self.request.user.organization_id:
            return qs.filter(id=self.request.user.organization_id)
        return qs.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsSuperAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        org = serializer.save()
        log_audit_event(self.request.user, "ORG_CREATED", "Organization", str(org.id), org.name, self.request)


class UserViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUserRole]
    filterset_fields = ["role", "organization", "is_active"]
    search_fields = ["email", "first_name", "last_name", "job_title"]
    ordering_fields = ["email", "role", "created_at"]

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related("organization")
        if user.role == RoleChoices.SUPER_ADMIN or user.is_superuser:
            return qs
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id)
        return qs.none()

    def get_serializer_class(self):
        if self.action == "create":
            return UserAdminCreateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action == "engineers":
            return [permissions.IsAuthenticated()]
        return [IsAdminUserRole()]

    @action(detail=False, methods=["get"])
    def engineers(self, request):
        qs = User.objects.filter(
            role__in=[RoleChoices.MAINTENANCE_ENGINEER, RoleChoices.ORG_ADMIN, RoleChoices.SUPER_ADMIN],
            is_active=True,
        ).select_related("organization")
        if request.user.role != RoleChoices.SUPER_ADMIN and request.user.organization_id:
            qs = qs.filter(organization_id=request.user.organization_id)
        return Response(UserSerializer(qs, many=True).data)

    def perform_create(self, serializer):
        created = serializer.save()
        log_audit_event(self.request.user, "USER_CREATED", "User", str(created.id), created.email, self.request)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        target = self.get_object()
        target.is_active = True
        target.save(update_fields=["is_active"])
        log_audit_event(request.user, "USER_ACTIVATED", "User", str(target.id), target.email, request)
        return Response({"id": str(target.id), "is_active": True})

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        target = self.get_object()
        if target.id == request.user.id:
            return Response({"detail": "You cannot deactivate your own account."}, status=status.HTTP_400_BAD_REQUEST)
        target.is_active = False
        target.save(update_fields=["is_active"])
        log_audit_event(request.user, "USER_DEACTIVATED", "User", str(target.id), target.email, request)
        return Response({"id": str(target.id), "is_active": False})

    def perform_update(self, serializer):
        updated = serializer.save()
        log_audit_event(self.request.user, "USER_UPDATED", "User", str(updated.id), updated.email, self.request)


class UserActivityView(APIView):
    """Return recent authenticated user activity trail."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from apps.audit.models import AuditLog
        from apps.audit.serializers import AuditLogSerializer
        logs = AuditLog.objects.filter(actor=request.user).order_by("-created_at")[:25]
        return Response({"count": len(logs), "results": AuditLogSerializer(logs, many=True).data})
