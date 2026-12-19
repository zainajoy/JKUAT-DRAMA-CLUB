from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("dramaapp", "0014_alter_member_membership_status_membertask"),
    ]

    operations = [
        migrations.AlterField(
            model_name="committeeappointment",
            name="position",
            field=models.CharField(
                choices=[
                    ("chairperson", "Chairperson"),
                    ("vice_chairperson", "Vice Chairperson"),
                    ("director", "Director"),
                    ("patron", "Patron"),
                    ("secretary", "Secretary"),
                    ("organising_secretary", "Organising Secretary"),
                    ("treasurer", "Treasurer"),
                    ("costume_manager", "Costume Manager"),
                    ("deputy_costume_manager", "Deputy Costume Manager"),
                    ("social_media_officer", "Social Media Officer"),
                ],
                max_length=30,
            ),
        ),
    ]
