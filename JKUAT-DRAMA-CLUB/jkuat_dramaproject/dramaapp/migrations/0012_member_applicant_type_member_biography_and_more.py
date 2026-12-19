
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.utils import timezone

def populate_updated_at(apps, schema_editor):
    Member = apps.get_model("dramaapp", "Member")
    Member.objects.filter(updated_at__isnull=True).update(
        updated_at=timezone.now()
    )

class Migration(migrations.Migration):

    dependencies = [
        ("dramaapp", "0011_alter_member_id_alter_member_registrationnumber"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="member",
            name="applicant_type",
            field=models.CharField(
                choices=[
                    ("student", "JKUAT Student"),
                    ("external", "External Creative"),
                ],
                default="student",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="member",
            name="biography",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="member",
            name="creative_area",
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AddField(
            model_name="member",
            name="membership_status",
            field=models.CharField(
                choices=[
                    ("legacy_review", "Legacy — Awaiting Verification"),
                    ("pending", "Pending Review"),
                    ("approved", "Approved — Awaiting Payment"),
                    ("active", "Active"),
                    ("rejected", "Rejected"),
                    ("suspended", "Suspended"),
                ],
                default="legacy_review",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="member",
            name="payment_status",
            field=models.CharField(
                choices=[
                    ("unpaid", "Unpaid"),
                    ("pending", "Payment Pending"),
                    ("paid", "Paid"),
                    ("waived", "Payment Waived"),
                ],
                default="unpaid",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="member",
            name="user",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="club_membership",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AlterField(
            model_name="member",
            name="course",
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AlterField(
            model_name="member",
            name="department",
            field=models.CharField(blank=True, max_length=255),
        ),
        migrations.AlterField(
            model_name="member",
            name="phonenumber",
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name="member",
            name="updated_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(
            populate_updated_at,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="member",
            name="updated_at",
            field=models.DateTimeField(auto_now=True),
        ),
    ]