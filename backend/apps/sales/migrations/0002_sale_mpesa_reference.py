from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("sales", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="sale",
            name="mpesa_reference",
            field=models.CharField(blank=True, max_length=10, null=True, unique=True),
        ),
        migrations.AddField(
            model_name="sale",
            name="mpesa_verification_status",
            field=models.CharField(
                choices=[
                    ("not_applicable", "Not applicable"),
                    ("unverified", "Unverified"),
                    ("reconciled", "Reconciled"),
                ],
                default="not_applicable",
                max_length=20,
            ),
        ),
    ]
