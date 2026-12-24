from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("operations", "0002_maint_status_date_idx")]
    operations = [
        migrations.AddIndex(
            model_name="repairrecord",
            index=models.Index(fields=["product", "repair_date"], name="ops_repair_prod_date_idx"),
        ),
    ]
