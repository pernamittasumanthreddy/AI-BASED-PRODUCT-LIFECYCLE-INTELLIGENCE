from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("products", "0001_initial")]
    operations = [
        migrations.AddIndex(
            model_name="product",
            index=models.Index(fields=["organization", "lifecycle_status"], name="products_pr_org_stage_idx"),
        ),
    ]
