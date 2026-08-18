from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0003_contract_repairs")]
    operations = [
        migrations.AddField(model_name="watchitem", name="owner_value", field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True)),
        migrations.AddField(model_name="watchitem", name="ownership_disclosure", field=models.CharField(blank=True, max_length=500)),
        migrations.AddField(model_name="watchitem", name="sale_status", field=models.CharField(default="NOT_LISTED", max_length=20)),
    ]
