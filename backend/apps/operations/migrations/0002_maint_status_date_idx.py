from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("operations", "0001_initial")]
    operations = [
        migrations.AddIndex(
            model_name="maintenancerecord",
            index=models.Index(fields=["status", "scheduled_date"], name="ops_maint_status_date_idx"),
        ),
    ]
