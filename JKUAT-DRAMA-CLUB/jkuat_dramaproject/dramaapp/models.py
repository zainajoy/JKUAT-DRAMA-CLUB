
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Member(models.Model):

    APPLICANT_TYPES = [
        ("student", "JKUAT Student"),
        ("external", "External Creative"),
    ]

    MEMBERSHIP_STATUS_CHOICES = [
        ("legacy_review", "Legacy — Awaiting Verification"),
        ("pending", "Pending Review"),
        ("approved", "Approved"),
        ("active", "Active"),
        ("rejected", "Rejected"),
        ("suspended", "Suspended"),
    ]

    PAYMENT_STATUS_CHOICES = [
        ("unpaid", "Unpaid"),
        ("pending", "Payment Pending"),
        ("paid", "Paid"),
        ("waived", "Payment Waived"),
    ]

    id = models.BigAutoField(primary_key=True)

    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="club_membership",
    )

    applicant_type = models.CharField(
        max_length=20,
        choices=APPLICANT_TYPES,
        default="student",
    )

    registrationnumber = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
    )

    name = models.CharField(max_length=200)
    course = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=255, blank=True)
    creative_area = models.CharField(max_length=255, blank=True)
    biography = models.TextField(blank=True)

    photo = models.ImageField(
        upload_to="member-photos/",
        blank=True,
    )

    phonenumber = models.CharField(
        max_length=20,
        null=True,
        blank=True,
    )

    membership_status = models.CharField(
        max_length=20,
        choices=MEMBERSHIP_STATUS_CHOICES,
        default="legacy_review",
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="unpaid",
    )

    date_joined = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class MembershipApplication(models.Model):

    APPLICANT_TYPES = [
        ("student", "JKUAT Student"),
        ("external", "External Creative"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    applicant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="membership_applications",
    )

    applicant_type = models.CharField(
        max_length=20,
        choices=APPLICANT_TYPES,
    )

    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20)

    registration_number = models.CharField(
        max_length=30,
        blank=True,
    )

    course = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=255, blank=True)
    creative_area = models.CharField(max_length=255, blank=True)
    reason_for_joining = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_membership_applications",
    )

    review_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.full_name} - {self.get_status_display()}"


class CommitteeAppointment(models.Model):

    POSITION_CHOICES = [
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
    ]

    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="committee_appointments",
    )

    position = models.CharField(
        max_length=30,
        choices=POSITION_CHOICES,
    )

    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    permissions = models.JSONField(
        default=dict,
        blank=True,
    )

    appointed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["position", "-start_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["member"],
                condition=models.Q(is_active=True),
                name="one_active_committee_position_per_member",
            ),
            models.UniqueConstraint(
                fields=["position"],
                condition=models.Q(is_active=True),
                name="one_active_holder_per_committee_position",
            ),
        ]

    def __str__(self):
        return f"{self.member.name} — {self.get_position_display()}"

    def has_permission(self, permission):
        return self.permissions.get(
            permission,
            self.DEFAULT_PERMISSIONS.get(self.position, {}).get(
                permission,
                False,
            ),
        )

    DEFAULT_PERMISSIONS = {
        "chairperson": {
            "review_applications": True,
            "manage_members": True,
            "manage_events": True,
            "manage_productions": True,
            "view_finances": True,
            "manage_finances": True,
            "manage_costumes": True,
            "manage_publicity": True,
            "manage_committee": True,
            "manage_tasks": True,
            "manage_gallery": True,
            "manage_auditions": True,
            "review_auditions": True,
            "manage_announcements": True,
            "view_activity_log": True,
        },
        "vice_chairperson": {
            "review_applications": True,
            "manage_members": True,
            "manage_events": True,
            "manage_productions": True,
            "view_finances": True,
            "manage_costumes": True,
            "manage_publicity": True,
            "manage_tasks": True,
            "manage_gallery": True,
            "manage_auditions": True,
            "review_auditions": True,
            "manage_announcements": True,
        },
        "director": {
            "manage_productions": True,
            "manage_events": True,
        },
        "secretary": {
            "review_applications": True,
            "manage_members": True,
            "manage_events": True,
            "manage_tasks": True,
            "review_auditions": True,
            "manage_announcements": True,
            "view_activity_log": True,
        },
        "organising_secretary": {
            "manage_events": True,
            "manage_tasks": True,
            "manage_gallery": True,
            "manage_auditions": True,
            "review_auditions": True,
        },
        "treasurer": {
            "view_finances": True,
            "manage_finances": True,
        },
        "costume_manager": {
            "manage_costumes": True,
        },
        "deputy_costume_manager": {
            "manage_costumes": True,
        },
        "social_media_officer": {
            "manage_publicity": True,
            "manage_gallery": True,
            "manage_announcements": True,
        },
    }


class MemberTask(models.Model):

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("normal", "Normal"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]

    STATUS_CHOICES = [
        ("assigned", "Assigned"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
    ]

    member = models.ForeignKey(
        Member,
        on_delete=models.CASCADE,
        related_name="tasks",
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default="normal",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="assigned",
    )

    due_date = models.DateField(
        null=True,
        blank=True,
    )

    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_club_tasks",
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["status", "due_date", "-created_at"]

    def __str__(self):
        return f"{self.title} — {self.member.name}"


class Event(models.Model):

    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("ongoing", "Ongoing"),
        ("completed", "Completed"),
        ("postponed", "Postponed"),
        ("cancelled", "Cancelled"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    poster = models.ImageField(upload_to="events/", blank=True)
    date = models.DateField()
    location = models.CharField(max_length=255)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    postponed_to = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="upcoming",
    )

    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "start_time"]

    def __str__(self):
        return self.title


class Production(models.Model):

    CATEGORY_CHOICES = [
        ("Theatre", "Theatre"),
        ("Film", "Film"),
        ("Spoken Word", "Spoken Word"),
        ("Musical", "Musical"),
        ("Other", "Other"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default="Theatre",
    )

    poster = models.ImageField(
        upload_to="productions/",
        blank=True,
    )

    video_url = models.URLField(max_length=500, blank=True)
    production_date = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-production_date", "-created_at"]

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    CATEGORY_CHOICES = [
        ("productions", "Productions"),
        ("rehearsals", "Rehearsals"),
        ("events", "Events"),
        ("auditions", "Auditions"),
        ("behind_the_scenes", "Behind the Scenes"),
    ]

    title = models.CharField(max_length=180)
    image = models.ImageField(upload_to="gallery/%Y/%m/")
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="events")
    description = models.TextField(blank=True)
    captured_on = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="club_gallery_uploads")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-captured_on", "-created_at"]

    def __str__(self):
        return self.title


class Audition(models.Model):
    title = models.CharField(max_length=180)
    description = models.TextField()
    roles_available = models.TextField(blank=True, help_text="List the roles or creative opportunities available.")
    location = models.CharField(max_length=255, blank=True)
    audition_date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    application_deadline = models.DateTimeField(null=True, blank=True)
    contact_email = models.EmailField(blank=True)
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_club_auditions")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["audition_date", "start_time"]

    @property
    def applications_open(self):
        return (
            self.is_published
            and self.audition_date >= timezone.localdate()
            and (self.application_deadline is None or self.application_deadline >= timezone.now())
        )

    def __str__(self):
        return self.title


class AuditionApplication(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending Review"),
        ("shortlisted", "Shortlisted"),
        ("accepted", "Accepted"),
        ("rejected", "Not Selected"),
    ]
    APPLICANT_TYPES = [("student", "JKUAT Student"), ("external", "External Creative")]

    audition = models.ForeignKey(Audition, on_delete=models.CASCADE, related_name="applications")
    full_name = models.CharField(max_length=180)
    email = models.EmailField()
    phone_number = models.CharField(max_length=25)
    applicant_type = models.CharField(max_length=20, choices=APPLICANT_TYPES, default="student")
    registration_number = models.CharField(max_length=30, blank=True)
    course = models.CharField(max_length=180, blank=True)
    department = models.CharField(max_length=180, blank=True)
    role_applied_for = models.CharField(max_length=180)
    experience = models.TextField(blank=True)
    availability = models.TextField(blank=True)
    motivation = models.TextField()
    portfolio_url = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    review_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_audition_applications")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [models.UniqueConstraint(fields=["audition", "email"], name="uniq_audition_app_email")]

    def __str__(self):
        return f"{self.full_name} — {self.audition.title}"


class Announcement(models.Model):
    CATEGORY_CHOICES = [
        ("general", "General"),
        ("events", "Events"),
        ("productions", "Productions"),
        ("auditions", "Auditions"),
        ("membership", "Membership"),
    ]
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    summary = models.CharField(max_length=280, blank=True)
    body = models.TextField()
    image = models.ImageField(upload_to="announcements/%Y/%m/", blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="general")
    is_published = models.BooleanField(default=False)
    is_pinned = models.BooleanField(default=False)
    publish_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="club_announcements")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_pinned", "-publish_at", "-created_at"]

    def __str__(self):
        return self.title


class ActivityLog(models.Model):
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="club_activity_entries")
    action = models.CharField(max_length=80)
    object_type = models.CharField(max_length=80, blank=True)
    object_id = models.CharField(max_length=80, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action}: {self.description[:70]}"


class Notification(models.Model):
    CATEGORY_CHOICES = [
        ("membership", "Membership"),
        ("committee", "Committee"),
        ("tasks", "Tasks"),
        ("events", "Events"),
        ("system", "System"),
    ]
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="club_notifications")
    title = models.CharField(max_length=180)
    message = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="system")
    target_url = models.CharField(max_length=500, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["recipient", "read_at", "-created_at"], name="notif_user_read_idx")]

    def __str__(self):
        return f"{self.title} — {self.recipient.username}"


class CommitteeApplication(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("shortlisted", "Shortlisted"),
        ("approved", "Approved / Appointed"),
        ("rejected", "Not Selected"),
        ("withdrawn", "Withdrawn"),
    ]
    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="committee_applications")
    position = models.CharField(max_length=30, choices=CommitteeAppointment.POSITION_CHOICES)
    statement = models.TextField(help_text="Explain why you are suitable for this position.")
    experience = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    review_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_committee_applications")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [models.UniqueConstraint(fields=["member", "position"], condition=models.Q(status__in=["pending", "shortlisted"]), name="uniq_open_committee_candidate")]

    def __str__(self):
        return f"{self.member.name} — {self.get_position_display()}"


class EventRegistration(models.Model):
    STATUS_CHOICES = [("registered", "Registered"), ("attended", "Attended"), ("cancelled", "Cancelled")]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="event_registrations")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="registered")
    check_in_code = models.CharField(max_length=48, unique=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_in_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="event_checkins_recorded")

    class Meta:
        ordering = ["-registered_at"]
        constraints = [models.UniqueConstraint(fields=["event", "member"], name="uniq_event_member_registration")]

    def __str__(self):
        return f"{self.member.name} — {self.event.title}"
