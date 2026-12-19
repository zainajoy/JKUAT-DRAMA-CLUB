import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("dramaapp", "0016_complete_website_modules"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Notification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("message", models.TextField()),
                ("category", models.CharField(choices=[("membership", "Membership"), ("committee", "Committee"), ("tasks", "Tasks"), ("events", "Events"), ("system", "System")], default="system", max_length=20)),
                ("target_url", models.CharField(blank=True, max_length=500)),
                ("read_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("recipient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="club_notifications", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="CommitteeApplication",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("position", models.CharField(choices=[("chairperson", "Chairperson"), ("vice_chairperson", "Vice Chairperson"), ("director", "Director"), ("patron", "Patron"), ("secretary", "Secretary"), ("organising_secretary", "Organising Secretary"), ("treasurer", "Treasurer"), ("costume_manager", "Costume Manager"), ("deputy_costume_manager", "Deputy Costume Manager"), ("social_media_officer", "Social Media Officer")], max_length=30)),
                ("statement", models.TextField(help_text="Explain why you are suitable for this position.")),
                ("experience", models.TextField(blank=True)),
                ("status", models.CharField(choices=[("pending", "Pending"), ("shortlisted", "Shortlisted"), ("approved", "Approved / Appointed"), ("rejected", "Not Selected"), ("withdrawn", "Withdrawn")], default="pending", max_length=20)),
                ("review_notes", models.TextField(blank=True)),
                ("reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("member", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="committee_applications", to="dramaapp.member")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reviewed_committee_applications", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-submitted_at"]},
        ),
        migrations.CreateModel(
            name="EventRegistration",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("registered", "Registered"), ("attended", "Attended"), ("cancelled", "Cancelled")], default="registered", max_length=20)),
                ("check_in_code", models.CharField(max_length=48, unique=True)),
                ("registered_at", models.DateTimeField(auto_now_add=True)),
                ("checked_in_at", models.DateTimeField(blank=True, null=True)),
                ("checked_in_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="event_checkins_recorded", to=settings.AUTH_USER_MODEL)),
                ("event", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="registrations", to="dramaapp.event")),
                ("member", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="event_registrations", to="dramaapp.member")),
            ],
            options={"ordering": ["-registered_at"]},
        ),
        migrations.AddIndex(
            model_name="notification",
            index=models.Index(fields=["recipient", "read_at", "-created_at"], name="notif_user_read_idx"),
        ),
        migrations.AddConstraint(
            model_name="committeeapplication",
            constraint=models.UniqueConstraint(condition=models.Q(("status__in", ["pending", "shortlisted"])), fields=("member", "position"), name="uniq_open_committee_candidate"),
        ),
        migrations.AddConstraint(
            model_name="eventregistration",
            constraint=models.UniqueConstraint(fields=("event", "member"), name="uniq_event_member_registration"),
        ),
    ]
