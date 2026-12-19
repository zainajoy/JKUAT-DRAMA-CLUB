
from django.db import migrations, models


def populate_member_ids(apps, schema_editor):
    Member = apps.get_model("dramaapp", "Member")

    for new_id, member in enumerate(
        Member.objects.order_by("registrationnumber").iterator(),
        start=1,
    ):
        Member.objects.filter(
            registrationnumber=member.registrationnumber
        ).update(id=new_id)


class Migration(migrations.Migration):

    dependencies = [
        ("dramaapp", "0009_membershipapplication"),
    ]

    operations = [
        migrations.AddField(
            model_name="member",
            name="id",
            field=models.BigIntegerField(
                blank=True,
                editable=False,
                null=True,
            ),
        ),
        migrations.RunPython(
            populate_member_ids,
            migrations.RunPython.noop,
        ),
    ]
