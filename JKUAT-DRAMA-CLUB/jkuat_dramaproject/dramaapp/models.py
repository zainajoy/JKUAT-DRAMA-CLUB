from django.db import models
from django.contrib.auth.models import User


class Member(models.Model):
    registrationnumber = models.CharField(max_length=20, primary_key=True)
    name = models.CharField(max_length=200)
    course = models.CharField(max_length=255)
    department = models.CharField(max_length=255)
    photo = models.ImageField(upload_to="member-photos/", blank=True)
    phonenumber = models.CharField(max_length=15, null=True, blank=True)
    date_joined = models.DateField(auto_now_add=True)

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

    # JKUAT student details
    registration_number = models.CharField(
        max_length=30,
        blank=True,
    )
    course = models.CharField(
        max_length=255,
        blank=True,
    )
    department = models.CharField(
        max_length=255,
        blank=True,
    )

    # External creative details
    creative_area = models.CharField(
        max_length=255,
        blank=True,
    )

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

    # Original scheduled event date
    date = models.DateField()

    location = models.CharField(max_length=255)

    # Event scheduling
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    postponed_to = models.DateField(null=True, blank=True)

    # Event management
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
    video_url = models.URLField(
        max_length=500,
        blank=True,
    )
    production_date = models.DateField(
        null=True,
        blank=True,
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-production_date", "-created_at"]

    def __str__(self):
        return self.title


         