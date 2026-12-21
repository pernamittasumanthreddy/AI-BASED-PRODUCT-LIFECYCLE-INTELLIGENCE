from django.contrib.auth import authenticate
from django.conf import settings
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Organization, RoleChoices, User


class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(read_only=True, default=0)
    product_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "slug",
            "industry",
            "country",
            "city",
            "contact_email",
            "sustainability_target_pct",
            "is_active",
            "member_count",
            "product_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "role_display",
            "organization",
            "organization_name",
            "job_title",
            "phone",
            "specialization",
            "preferred_theme",
            "is_active",
            "last_active_at",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "last_active_at"]

    def get_full_name(self, obj: User) -> str:
        name = obj.get_full_name().strip()
        return name or obj.email


class UserAdminCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "role",
            "organization",
            "job_title",
            "phone",
            "specialization",
            "is_active",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    organization_name = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
            "job_title",
            "phone",
            "organization_name",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        org_name = validated_data.pop("organization_name", "").strip()
        organization = None
        if org_name:
            slug = org_name.lower().replace(" ", "-")[:180]
            organization, _ = Organization.objects.get_or_create(
                name=org_name,
                defaults={"slug": slug, "contact_email": validated_data["email"]},
            )
        password = validated_data.pop("password")
        user = User.objects.create_user(
            password=password,
            role=RoleChoices.CUSTOMER,
            organization=organization,
            **validated_data,
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password", "")

        existing = User.objects.filter(email__iexact=email).first()
        if existing and existing.is_locked:
            raise serializers.ValidationError(
                "Account temporarily locked after too many failed sign-in attempts. Please try again later."
            )

        user = authenticate(request=self.context.get("request"), username=email, password=password)
        if not user:
            if existing:
                existing.record_failed_login(
                    max_attempts=settings.MAX_FAILED_LOGIN_ATTEMPTS,
                    lockout_minutes=settings.LOGIN_LOCKOUT_MINUTES,
                )
            raise serializers.ValidationError("Invalid email address or password.")

        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")

        user.reset_login_attempts()
        refresh = RefreshToken.for_user(user)
        return {
            "user": UserSerializer(user).data,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }
