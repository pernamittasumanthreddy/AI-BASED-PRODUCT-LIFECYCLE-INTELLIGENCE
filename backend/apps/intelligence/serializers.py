from rest_framework import serializers
from .models import (
    FailureRiskAssessment,
    LifespanPrediction,
    MLModelVersion,
    PredictionLog,
    ProductHealthAssessment,
    Recommendation,
)


class MLModelVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModelVersion
        fields = "__all__"


class ProductHealthAssessmentSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = ProductHealthAssessment
        fields = "__all__"


class LifespanPredictionSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = LifespanPrediction
        fields = "__all__"


class FailureRiskAssessmentSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = FailureRiskAssessment
        fields = "__all__"


class RecommendationSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    category_name = serializers.CharField(source="product.category.name", read_only=True)
    health_score = serializers.DecimalField(
        source="product.current_health_score", max_digits=5, decimal_places=2, read_only=True
    )
    rul_months = serializers.DecimalField(
        source="product.remaining_useful_life_months", max_digits=6, decimal_places=1, read_only=True
    )

    class Meta:
        model = Recommendation
        fields = "__all__"


class PredictionLogSerializer(serializers.ModelSerializer):
    product_code = serializers.CharField(source="product.product_code", read_only=True, default=None)

    class Meta:
        model = PredictionLog
        fields = "__all__"
