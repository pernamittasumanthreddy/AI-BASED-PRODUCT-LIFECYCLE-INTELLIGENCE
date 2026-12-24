"""Tests for snapshot_sustainability management command."""
import pytest
from django.core.management import call_command

from apps.circularity.models import SustainabilityMetric


@pytest.mark.django_db
def test_snapshot_sustainability_command():
    call_command("snapshot_sustainability", period="2026-12")
    call_command("snapshot_sustainability", period="2026-12")
    assert SustainabilityMetric.objects.filter(period_label="2026-12").count() == 1
