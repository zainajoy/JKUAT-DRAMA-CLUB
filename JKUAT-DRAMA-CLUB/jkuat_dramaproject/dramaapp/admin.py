
from django.contrib import admin

from .models import (
    Member,
    Event,
    Production,
    CommitteeAppointment,
    MemberTask,
    MembershipApplication,
    GalleryImage,
    Audition,
    AuditionApplication,
    Announcement,
    ActivityLog,
    Notification,
    CommitteeApplication,
    EventRegistration,
)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "applicant_type",
        "membership_status",
        "payment_status",
        "registrationnumber",
        "user",
        "date_joined",
    )

    list_filter = (
        "applicant_type",
        "membership_status",
        "payment_status",
    )

    search_fields = (
        "name",
        "registrationnumber",
        "course",
        "department",
        "creative_area",
        "user__username",
        "user__email",
    )

    readonly_fields = (
        "date_joined",
        "updated_at",
    )


@admin.register(CommitteeAppointment)
class CommitteeAppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "member",
        "position",
        "start_date",
        "end_date",
        "is_active",
        "appointed_at",
    )

    list_filter = (
        "position",
        "is_active",
        "start_date",
    )

    search_fields = (
        "member__name",
        "member__registrationnumber",
        "member__user__username",
    )

    autocomplete_fields = ("member",)

    readonly_fields = ("appointed_at",)

    fieldsets = (
        ("Appointment", {
            "fields": (
                "member",
                "position",
                "start_date",
                "end_date",
                "is_active",
            )
        }),
        ("Permissions", {
            "fields": ("permissions",),
            "description": (
                "Leave unspecified permissions to use "
                "the default permissions for this position."
            ),
        }),
        ("Additional information", {
            "fields": (
                "notes",
                "appointed_at",
            )
        }),
    )


@admin.register(MemberTask)
class MemberTaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "member",
        "priority",
        "status",
        "due_date",
        "assigned_by",
        "created_at",
    )

    list_filter = (
        "priority",
        "status",
        "due_date",
    )

    search_fields = (
        "title",
        "description",
        "member__name",
        "member__registrationnumber",
        "assigned_by__username",
    )

    autocomplete_fields = (
        "member",
        "assigned_by",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "completed_at",
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "date",
        "location",
        "status",
        "is_published",
    )

    search_fields = ("title", "location")

    list_filter = (
        "date",
        "status",
        "is_published",
    )


@admin.register(Production)
class ProductionAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "production_date",
        "is_published",
        "updated_at",
    )

    list_filter = (
        "category",
        "is_published",
    )

    search_fields = ("title", "description")

    list_editable = ("is_published",)


@admin.register(MembershipApplication)
class MembershipApplicationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "applicant_type", "status", "submitted_at", "reviewed_by")
    list_filter = ("applicant_type", "status", "submitted_at")
    search_fields = ("full_name", "email", "registration_number", "applicant__username")
    readonly_fields = ("submitted_at", "updated_at", "reviewed_at")


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "captured_on", "uploaded_by")
    list_filter = ("category", "is_published")
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Audition)
class AuditionAdmin(admin.ModelAdmin):
    list_display = ("title", "audition_date", "application_deadline", "is_published")
    list_filter = ("is_published", "audition_date")
    search_fields = ("title", "description", "location")
    readonly_fields = ("created_at", "updated_at")


@admin.register(AuditionApplication)
class AuditionApplicationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "audition", "role_applied_for", "status", "submitted_at")
    list_filter = ("status", "applicant_type", "submitted_at")
    search_fields = ("full_name", "email", "phone_number", "registration_number", "audition__title")
    readonly_fields = ("submitted_at", "reviewed_at")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "is_pinned", "publish_at", "expires_at")
    list_filter = ("category", "is_published", "is_pinned")
    search_fields = ("title", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "object_type", "object_id")
    list_filter = ("action", "object_type", "created_at")
    search_fields = ("description", "actor__username", "object_id")
    readonly_fields = ("actor", "action", "object_type", "object_id", "description", "ip_address", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "recipient", "category", "read_at", "created_at")
    list_filter = ("category", "read_at", "created_at")
    search_fields = ("title", "message", "recipient__username", "recipient__email")
    readonly_fields = ("created_at",)


@admin.register(CommitteeApplication)
class CommitteeApplicationAdmin(admin.ModelAdmin):
    list_display = ("member", "position", "status", "submitted_at", "reviewed_by")
    list_filter = ("position", "status", "submitted_at")
    search_fields = ("member__name", "member__user__username", "statement", "experience")
    readonly_fields = ("submitted_at", "updated_at", "reviewed_at")


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ("event", "member", "status", "registered_at", "checked_in_at")
    list_filter = ("status", "event")
    search_fields = ("event__title", "member__name", "check_in_code")
    readonly_fields = ("check_in_code", "registered_at", "checked_in_at")
