from django.db import migrations, models
import django.db.models.deletion


def attribute_existing_entries(apps, schema_editor):
    Entry = apps.get_model("customers", "CustomerAccountEntry")
    for entry in Entry.objects.select_related("sale", "created_by").iterator():
        branch_id = None
        if entry.sale_id:
            branch_id = entry.sale.branch_id
        elif entry.created_by_id:
            branch_id = entry.created_by.branch_id
        if branch_id:
            Entry.objects.filter(pk=entry.pk).update(branch_id=branch_id)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
        ("customers", "0001_initial"),
        ("sales", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="customeraccountentry",
            name="branch",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="customer_account_entries",
                to="accounts.branch",
            ),
        ),
        migrations.RunPython(attribute_existing_entries, migrations.RunPython.noop),
        migrations.AddIndex(
            model_name="customeraccountentry",
            index=models.Index(fields=["branch", "customer", "created_at"], name="custacct_branch_cust_date"),
        ),
    ]
