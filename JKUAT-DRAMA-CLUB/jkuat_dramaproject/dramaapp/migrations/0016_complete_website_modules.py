import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("dramaapp", "0015_committee_patron_position"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="GalleryImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("image", models.ImageField(upload_to="gallery/%Y/%m/")),
                ("category", models.CharField(choices=[("productions", "Productions"), ("rehearsals", "Rehearsals"), ("events", "Events"), ("auditions", "Auditions"), ("behind_the_scenes", "Behind the Scenes")], default="events", max_length=30)),
                ("description", models.TextField(blank=True)),
                ("captured_on", models.DateField(blank=True, null=True)),
                ("is_published", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("uploaded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="club_gallery_uploads", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-captured_on", "-created_at"]},
        ),
        migrations.CreateModel(
            name="Audition",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("description", models.TextField()),
                ("roles_available", models.TextField(blank=True, help_text="List the roles or creative opportunities available.")),
                ("location", models.CharField(blank=True, max_length=255)),
                ("audition_date", models.DateField()),
                ("start_time", models.TimeField(blank=True, null=True)),
                ("end_time", models.TimeField(blank=True, null=True)),
                ("application_deadline", models.DateTimeField(blank=True, null=True)),
                ("contact_email", models.EmailField(blank=True, max_length=254)),
                ("is_published", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_club_auditions", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["audition_date", "start_time"]},
        ),
        migrations.CreateModel(
            name="Announcement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("slug", models.SlugField(max_length=200, unique=True)),
                ("summary", models.CharField(blank=True, max_length=280)),
                ("body", models.TextField()),
                ("image", models.ImageField(blank=True, upload_to="announcements/%Y/%m/")),
                ("category", models.CharField(choices=[("general", "General"), ("events", "Events"), ("productions", "Productions"), ("auditions", "Auditions"), ("membership", "Membership")], default="general", max_length=20)),
                ("is_published", models.BooleanField(default=False)),
                ("is_pinned", models.BooleanField(default=False)),
                ("publish_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("expires_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="club_announcements", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-is_pinned", "-publish_at", "-created_at"]},
        ),
        migrations.CreateModel(
            name="AuditionApplication",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=180)),
                ("email", models.EmailField(max_length=254)),
                ("phone_number", models.CharField(max_length=25)),
                ("applicant_type", models.CharField(choices=[("student", "JKUAT Student"), ("external", "External Creative")], default="student", max_length=20)),
                ("registration_number", models.CharField(blank=True, max_length=30)),
                ("course", models.CharField(blank=True, max_length=180)),
                ("department", models.CharField(blank=True, max_length=180)),
                ("role_applied_for", models.CharField(max_length=180)),
                ("experience", models.TextField(blank=True)),
                ("availability", models.TextField(blank=True)),
                ("motivation", models.TextField()),
                ("portfolio_url", models.URLField(blank=True)),
                ("status", models.CharField(choices=[("pending", "Pending Review"), ("shortlisted", "Shortlisted"), ("accepted", "Accepted"), ("rejected", "Not Selected")], default="pending", max_length=20)),
                ("review_notes", models.TextField(blank=True)),
                ("reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("audition", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="applications", to="dramaapp.audition")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reviewed_audition_applications", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-submitted_at"]},
        ),
        migrations.AddConstraint(
            model_name="auditionapplication",
            constraint=models.UniqueConstraint(fields=("audition", "email"), name="uniq_audition_app_email"),
        ),
        migrations.CreateModel(
            name="ActivityLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("action", models.CharField(max_length=80)),
                ("object_type", models.CharField(blank=True, max_length=80)),
                ("object_id", models.CharField(blank=True, max_length=80)),
                ("description", models.TextField()),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="club_activity_entries", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
