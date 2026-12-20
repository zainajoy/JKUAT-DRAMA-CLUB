
from functools import wraps
import csv

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db import transaction, IntegrityError
from django.db.models import Case, When, Value, IntegerField, Q
from django.utils import timezone
from django.utils.text import slugify
from django.urls import reverse
from django.utils.crypto import get_random_string
from django.core.paginator import Paginator

from .models import (
    Member,
    Event,
    Production,
    MembershipApplication,
    CommitteeAppointment,
    MemberTask,
    GalleryImage,
    Audition,
    AuditionApplication,
    Announcement,
    ActivityLog,
    Notification,
    CommitteeApplication,
    EventRegistration,
)

from .forms import (
    memberForm,
    eventForm,
    ProductionForm,
    SignUpForm,
    MembershipApplicationForm,
    MemberTaskForm,
    CommitteeAppointmentForm,
    UserProfileForm,
    MemberProfileForm,
    GalleryImageForm,
    AuditionForm,
    AuditionApplicationForm,
    AuditionApplicationReviewForm,
    AnnouncementForm,
    CommitteeApplicationForm,
    CommitteeApplicationReviewForm,
)



# ============================================================
# COMMITTEE PERMISSIONS
# ============================================================

def committee_permission_required(permission):
    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")

            # Technical Django administrators retain access.
            if request.user.is_staff or request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            appointment = CommitteeAppointment.objects.filter(
                member__user=request.user,
                member__membership_status__in=["approved", "active"],
                is_active=True,
            ).first()

            if appointment is None:
                messages.error(
                    request,
                    "You do not have permission to perform this action.",
                )
                return redirect("dashboard")

            # Task management is restricted to the four agreed positions.
            if permission == "manage_tasks":
                authorised_positions = {
                    "chairperson",
                    "vice_chairperson",
                    "secretary",
                    "organising_secretary",
                }

                if appointment.position not in authorised_positions:
                    messages.error(
                        request,
                        "Only authorised committee positions can manage tasks.",
                    )
                    return redirect("dashboard")

            elif not appointment.has_permission(permission):
                messages.error(
                    request,
                    "You do not have permission to perform this action.",
                )
                return redirect("dashboard")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# ============================================================
# PUBLIC WEBSITE PAGES
# ============================================================

def homepage(request):
    leadership = CommitteeAppointment.objects.filter(
        is_active=True,
        member__membership_status__in=["approved", "active"],
    ).select_related("member").order_by("position")
    recent_productions = Production.objects.filter(
        is_published=True
    ).order_by("-production_date", "-created_at")[:3]
    upcoming_events = Event.objects.filter(
        is_published=True,
        status__in=["upcoming", "ongoing", "postponed"],
    ).order_by("date", "start_time")[:3]
    recent_gallery_images = GalleryImage.objects.filter(is_published=True)[:6]
    recent_announcements = Announcement.objects.filter(
        is_published=True, publish_at__lte=timezone.now()
    ).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=timezone.now())).order_by("-is_pinned", "-publish_at")[:3]
    upcoming_auditions = Audition.objects.filter(
        is_published=True, audition_date__gte=timezone.localdate()
    ).order_by("audition_date")[:3]
    return render(request, "dramaapp/homepage.html", {
        "leadership": leadership,
        "recent_productions": recent_productions,
        "upcoming_events": upcoming_events,
        "recent_gallery_images": recent_gallery_images,
        "recent_announcements": recent_announcements,
        "upcoming_auditions": upcoming_auditions,
    })


def home(request):
    # The legacy page displayed student registration and phone details publicly.
    # Send visitors to the public homepage instead of exposing member records.
    return redirect("root_homepage")


def contacts(request):
    return render(request, "dramaapp/contacts.html")


def productions(request):
    production_list = Production.objects.filter(
        is_published=True
    )

    return render(
        request,
        "dramaapp/productions.html",
        {"productions": production_list},
    )


def production_detail(request, pk):
    production = get_object_or_404(
        Production,
        pk=pk,
        is_published=True,
    )

    related_productions = Production.objects.filter(
        is_published=True,
        category=production.category,
    ).exclude(pk=production.pk)[:3]

    return render(
        request,
        "dramaapp/production_detail.html",
        {
            "production": production,
            "related_productions": related_productions,
        },
    )


def event(request):
    events = Event.objects.filter(
        is_published=True
    ).annotate(
        status_order=Case(
            When(status="ongoing", then=Value(1)),
            When(status="upcoming", then=Value(2)),
            When(status="postponed", then=Value(3)),
            When(status="completed", then=Value(4)),
            When(status="cancelled", then=Value(5)),
            default=Value(6),
            output_field=IntegerField(),
        )
    ).order_by(
        "status_order",
        "date",
        "start_time",
    )

    member = get_member_for_user(request.user) if request.user.is_authenticated else None
    registered_event_ids = set(EventRegistration.objects.filter(member=member).exclude(status="cancelled").values_list("event_id", flat=True)) if member else set()
    return render(
        request,
        "dramaapp/event.html",
        {"events": events, "event_member": member, "registered_event_ids": registered_event_ids, "can_register_for_events": has_membership_access(member)},
    )


# ============================================================
# PRODUCTION MANAGEMENT
# ============================================================

@committee_permission_required("manage_productions")
def manage_productions(request):
    production_list = Production.objects.all().order_by(
        "-production_date"
    )

    return render(
        request,
        "dramaapp/manage_productions.html",
        {"productions": production_list},
    )


@committee_permission_required("manage_productions")
def create_production(request):
    if request.method == "POST":
        form = ProductionForm(request.POST, request.FILES)

        if form.is_valid():
            production = form.save()
            record_activity(request, "production_create", "Production", production.pk, f"Created production: {production.title}")

            messages.success(
                request,
                f'"{production.title}" was created successfully.',
            )

            return redirect("manage_productions")
    else:
        form = ProductionForm()

    return render(
        request,
        "dramaapp/production_form.html",
        {
            "form": form,
            "page_title": "Add Production",
            "submit_label": "Create Production",
        },
    )


@committee_permission_required("manage_productions")
def update_production(request, pk):
    production = get_object_or_404(Production, pk=pk)

    if request.method == "POST":
        form = ProductionForm(
            request.POST,
            request.FILES,
            instance=production,
        )

        if form.is_valid():
            updated_production = form.save()
            record_activity(request, "production_update", "Production", updated_production.pk, f"Updated production: {updated_production.title}")

            messages.success(
                request,
                f'"{updated_production.title}" was updated successfully.',
            )

            return redirect("manage_productions")
    else:
        form = ProductionForm(instance=production)

    return render(
        request,
        "dramaapp/production_form.html",
        {
            "form": form,
            "production": production,
            "page_title": "Edit Production",
            "submit_label": "Save Changes",
        },
    )


@committee_permission_required("manage_productions")
def delete_production(request, pk):
    production = get_object_or_404(Production, pk=pk)

    if request.method == "POST":
        production_title = production.title
        production.delete()
        record_activity(request, "production_delete", "Production", pk, f"Deleted production: {production_title}")

        messages.success(
            request,
            f'"{production_title}" was deleted successfully.',
        )

        return redirect("manage_productions")

    return render(
        request,
        "dramaapp/production_confirm_delete.html",
        {"production": production},
    )


# ============================================================
# EVENT MANAGEMENT
# ============================================================

@committee_permission_required("manage_events")
def createEvent(request):
    if request.method == "POST":
        form = eventForm(request.POST, request.FILES)

        if form.is_valid():
            event_item = form.save()
            record_activity(request, "event_create", "Event", event_item.pk, f"Created event: {event_item.title}")

            messages.success(
                request,
                f'"{event_item.title}" was created successfully.',
            )

            return redirect("readALLevent")
    else:
        form = eventForm()

    return render(
        request,
        "dramaapp/event_form.html",
        {
            "form": form,
            "page_title": "Create Event",
            "submit_label": "Create Event",
        },
    )


@committee_permission_required("manage_events")
def readALLevent(request):
    events = Event.objects.all().order_by("-date", "-start_time")

    context = {
        "events": events,
        "total_events": Event.objects.count(),
        "published_events": Event.objects.filter(
            is_published=True
        ).count(),
        "upcoming_events": Event.objects.filter(
            status="upcoming",
            is_published=True,
        ).count(),
        "completed_events": Event.objects.filter(
            status="completed"
        ).count(),
        "postponed_events": Event.objects.filter(
            status="postponed"
        ).count(),
    }

    return render(
        request,
        "dramaapp/manage_events.html",
        context,
    )


@committee_permission_required("manage_events")
def updateEvent(request, pk):
    event_item = get_object_or_404(Event, pk=pk)

    if request.method == "POST":
        form = eventForm(
            request.POST,
            request.FILES,
            instance=event_item,
        )

        if form.is_valid():
            updated_event = form.save()
            record_activity(request, "event_update", "Event", updated_event.pk, f"Updated event: {updated_event.title}")

            messages.success(
                request,
                f'"{updated_event.title}" was updated successfully.',
            )

            return redirect("readALLevent")
    else:
        form = eventForm(instance=event_item)

    return render(
        request,
        "dramaapp/event_form.html",
        {
            "form": form,
            "event": event_item,
            "page_title": "Edit Event",
            "submit_label": "Save Changes",
        },
    )


@committee_permission_required("manage_events")
def deleteEvent(request, pk):
    event_item = get_object_or_404(Event, pk=pk)

    if request.method == "POST":
        event_title = event_item.title
        event_item.delete()
        record_activity(request, "event_delete", "Event", pk, f"Deleted event: {event_title}")

        messages.success(
            request,
            f'"{event_title}" was deleted successfully.',
        )

        return redirect("readALLevent")

    return render(
        request,
        "dramaapp/event_confirm_delete.html",
        {"event": event_item},
    )


# ============================================================
# AUTHENTICATION
# ============================================================
def signup(request):
    if request.user.is_authenticated:
        return redirect("root_homepage")

    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(
                request,
                user,
                backend="django.contrib.auth.backends.ModelBackend",
            )

            messages.success(
                request,
                "Your account has been created successfully. "
                "Welcome to JKUAT Drama Club!",
            )

            return redirect("root_homepage")

    else:
        form = SignUpForm()

    return render(
        request,
        "dramaapp/signny.html",
        {"form": form},
    )


def logout_view(request):
    logout(request)
    return redirect("homepage")


# ============================================================
# MEMBERSHIP APPLICATIONS
# ============================================================
@login_required(login_url="login")
def membership_application(request):
    existing_application = MembershipApplication.objects.filter(
        applicant=request.user,
        status__in=["pending", "approved"],
    ).first()

    if existing_application:
        return redirect("membership_application_submitted")

    if request.method == "POST":
        form = MembershipApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)

            application.applicant = request.user
            application.status = "pending"
            application.reviewed_by = None
            application.review_notes = ""
            application.reviewed_at = None

            application.save()

            notify_user(
                request.user,
                "Membership application received",
                "Your application has been submitted and is awaiting committee review.",
                "membership",
                reverse("membership_application_submitted"),
            )

            reviewers = User.objects.filter(
                is_staff=True,
                is_active=True,
            )

            for appointment in CommitteeAppointment.objects.filter(
                is_active=True
            ).select_related("member__user"):
                if (
                    appointment.has_permission("review_applications")
                    and appointment.member.user_id
                ):
                    reviewers = reviewers | User.objects.filter(
                        pk=appointment.member.user_id
                    )

            for reviewer in reviewers.distinct():
                notify_user(
                    reviewer,
                    "New membership application",
                    f"{application.full_name} submitted a membership application.",
                    "membership",
                    reverse("membership_applications_review"),
                )

            messages.success(
                request,
                "Your membership application has been submitted. "
                "The committee will review it.",
            )

            return redirect("membership_application_submitted")

    else:
        form = MembershipApplicationForm(
            initial={
                "email": request.user.email,
                "full_name": request.user.get_full_name(),
            }
        )

    return render(
        request,
        "dramaapp/membership_application.html",
        {"form": form},
    )


@login_required(login_url="login")
def membership_application_submitted(request):
    application = MembershipApplication.objects.filter(
        applicant=request.user,
    ).first()

    if application is None:
        messages.info(
            request,
            "You have not submitted a membership application yet.",
        )

        return redirect("membership_application")

    return render(
        request,
        "dramaapp/membership_application_submitted.html",
        {"application": application},
    )


# ============================================================
# MEMBERSHIP ACCESS
# ============================================================

def get_member_for_user(user):
    return Member.objects.filter(user=user).first()


def has_membership_access(member):
    return (
        member is not None
        and member.membership_status in ("approved", "active")
    )


@login_required(login_url="login")
def membership_page(request):
    member = get_member_for_user(request.user)

    if not has_membership_access(member):
        messages.warning(
            request,
            "The private Membership Page is available after "
            "your membership application has been approved.",
        )
        return redirect("dashboard")

    appointment = CommitteeAppointment.objects.filter(
        member=member,
        is_active=True,
    ).first()

    tasks = MemberTask.objects.filter(
        member=member,
    ).select_related(
        "assigned_by",
    )

    context = {
        "member": member,
        "committee_appointment": appointment,
        "tasks": tasks,
        "assigned_tasks": tasks.filter(status="assigned"),
        "in_progress_tasks": tasks.filter(status="in_progress"),
        "completed_tasks": tasks.filter(status="completed"),
        "event_registrations": EventRegistration.objects.filter(member=member).exclude(status="cancelled").select_related("event")[:10],
        "is_committee_member": appointment is not None,
    }

    return render(
        request,
        "dramaapp/membership_page.html",
        context,
    )


# ============================================================
# COMMITTEE MEMBERSHIP APPLICATION REVIEW
# ============================================================

@login_required(login_url="login")
@committee_permission_required("review_applications")
def membership_applications_review(request):
    applications = MembershipApplication.objects.filter(
        status="pending"
    ).select_related("applicant")

    return render(
        request,
        "dramaapp/committee_applications.html",
        {"applications": applications},
    )


@login_required(login_url="login")
@committee_permission_required("review_applications")
def review_membership_application(request, pk):
    application = get_object_or_404(
        MembershipApplication.objects.select_related(
            "applicant",
            "reviewed_by",
        ),
        pk=pk,
    )

    if request.method == "POST":
        if application.status != "pending":
            messages.warning(
                request,
                "This application has already been reviewed.",
            )

            return redirect("membership_applications_review")

        action = request.POST.get("action")
        review_notes = request.POST.get(
            "review_notes",
            "",
        ).strip()

        if action == "reject":
            application.status = "rejected"
            application.reviewed_by = request.user
            application.review_notes = review_notes
            application.reviewed_at = timezone.now()
            application.save()
            notify_user(application.applicant, "Membership application update", "Your membership application was not approved. Sign in to your dashboard for the committee's review notes.", "membership", reverse("dashboard"))
            record_activity(request, "membership_reject", "MembershipApplication", application.pk, f"Rejected membership application for: {application.full_name}")

            messages.success(
                request,
                "The membership application has been rejected.",
            )

            return redirect("membership_applications_review")

        if action == "approve":
            if (
                application.applicant_type == "student"
                and request.POST.get("identity_verified") != "yes"
            ):
                messages.error(
                    request,
                    "Verify the applicant's identity against official "
                    "JKUAT records before approving this application.",
                )

                return redirect(
                    "review_membership_application",
                    pk=application.pk,
                )

            with transaction.atomic():
                member = Member.objects.select_for_update().filter(
                    user=application.applicant
                ).first()

                matching_member = None

                if application.applicant_type == "student":
                    registration_number = (
                        application.registration_number.strip()
                    )

                    matching_member = Member.objects.select_for_update().filter(
                        registrationnumber__iexact=registration_number
                    ).first()

                    if (
                        member
                        and matching_member
                        and member.pk != matching_member.pk
                    ):
                        messages.error(
                            request,
                            "The account and registration number point "
                            "to different member records. Approval is blocked.",
                        )

                        return redirect(
                            "review_membership_application",
                            pk=application.pk,
                        )

                    if matching_member:
                        member = matching_member

                    elif member and member.registrationnumber:
                        if (
                            member.registrationnumber.strip().casefold()
                            != registration_number.casefold()
                        ):
                            messages.error(
                                request,
                                "This account is already linked to a "
                                "different registration number.",
                            )

                            return redirect(
                                "review_membership_application",
                                pk=application.pk,
                            )

                if member and member.user_id not in (
                    None,
                    application.applicant_id,
                ):
                    messages.error(
                        request,
                        "This member record is already linked "
                        "to another account.",
                    )

                    return redirect(
                        "review_membership_application",
                        pk=application.pk,
                    )

                if member and member.membership_status in (
                    "active",
                    "suspended",
                ):
                    messages.error(
                        request,
                        "This member already has an active or suspended "
                        "membership. Please investigate before proceeding.",
                    )

                    return redirect(
                        "review_membership_application",
                        pk=application.pk,
                    )

                if member is None:
                    member = Member(
                        user=application.applicant,
                        applicant_type=application.applicant_type,
                        name=application.full_name,
                        phonenumber=application.phone_number,
                    )

                    if application.applicant_type == "student":
                        member.registrationnumber = (
                            application.registration_number.strip()
                        )
                        member.course = application.course
                        member.department = application.department
                    else:
                        member.registrationnumber = None
                        member.course = ""
                        member.department = ""
                        member.creative_area = application.creative_area

                else:
                    member.user = application.applicant
                    member.applicant_type = application.applicant_type

                    if not member.phonenumber:
                        member.phonenumber = application.phone_number

                # Approval grants membership access immediately.
                # Payment is tracked separately.
                if member.payment_status not in ("paid", "waived"):
                    member.payment_status = "unpaid"

                member.membership_status = "approved"
                member.save()

                application.status = "approved"
                application.reviewed_by = request.user
                application.review_notes = review_notes
                application.reviewed_at = timezone.now()
                application.save()
                notify_user(application.applicant, "Welcome to JKUAT Drama Club", "Your membership has been approved. Your private member access is now available; payment is tracked separately.", "membership", reverse("membership_page"))
                record_activity(request, "membership_approve", "MembershipApplication", application.pk, f"Approved membership application for: {application.full_name}")

            messages.success(
                request,
                "Application approved. The member can now access "
                "the private Membership Page. Payment is tracked separately.",
            )

            return redirect("membership_applications_review")

        messages.error(request, "Invalid review action.")

    return render(
        request,
        "dramaapp/committee_application_detail.html",
        {"application": application},
    )


# ============================================================
# TASK MANAGEMENT
# ============================================================

@login_required(login_url="login")
def my_tasks(request):
    member = get_member_for_user(request.user)

    if not has_membership_access(member):
        messages.warning(
            request,
            "Your membership must be approved before you can access tasks.",
        )
        return redirect("dashboard")

    tasks = MemberTask.objects.filter(
        member=member,
    ).select_related(
        "assigned_by",
    )

    return render(
        request,
        "dramaapp/my_tasks.html",
        {"tasks": tasks, "member": member},
    )


@login_required(login_url="login")
@committee_permission_required("manage_tasks")
def task_management(request):
    tasks = MemberTask.objects.select_related(
        "member",
        "assigned_by",
    ).all()

    context = {
        "tasks": tasks,
        "total_tasks": tasks.count(),
        "assigned_tasks": tasks.filter(status="assigned").count(),
        "in_progress_tasks": tasks.filter(status="in_progress").count(),
        "completed_tasks": tasks.filter(status="completed").count(),
    }

    return render(
        request,
        "dramaapp/task_management.html",
        context,
    )


@login_required(login_url="login")
@committee_permission_required("manage_tasks")
def create_task(request):
    if request.method == "POST":
        form = MemberTaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)
            task.assigned_by = request.user
            task.status = "assigned"
            task.completed_at = None
            task.save()
            notify_user(task.member.user, "New task assigned", f"A new task has been assigned to you: {task.title}.", "tasks", reverse("my_tasks"))
            record_activity(request, "task_assign", "MemberTask", task.pk, f"Assigned task '{task.title}' to {task.member.name}")

            messages.success(
                request,
                f'Task "{task.title}" assigned to {task.member.name}.',
            )

            return redirect("task_management")
    else:
        form = MemberTaskForm()

    return render(
        request,
        "dramaapp/task_form.html",
        {
            "form": form,
            "page_title": "Assign a Task",
            "submit_label": "Assign Task",
        },
    )


@login_required(login_url="login")
def update_task_status(request, pk):
    if request.method != "POST":
        return redirect("my_tasks")

    member = get_member_for_user(request.user)

    if not has_membership_access(member):
        messages.error(
            request,
            "You do not have access to member tasks.",
        )
        return redirect("dashboard")

    task = get_object_or_404(
        MemberTask,
        pk=pk,
        member=member,
    )

    new_status = request.POST.get("status")

    allowed_statuses = {
        "assigned",
        "in_progress",
        "completed",
    }

    if new_status not in allowed_statuses:
        messages.error(
            request,
            "Invalid task status.",
        )
        return redirect("my_tasks")

    task.status = new_status

    if new_status == "completed":
        if task.completed_at is None:
            task.completed_at = timezone.now()
    else:
        task.completed_at = None

    task.save(
        update_fields=[
            "status",
            "completed_at",
            "updated_at",
        ]
    )

    record_activity(request, "task_status_update", "MemberTask", task.pk, f"Updated task status for: {task.title}")
    messages.success(
        request,
        f'Task "{task.title}" status updated.',
    )

    return redirect("my_tasks")


# ============================================================
# MEMBER AND COMMITTEE DASHBOARD
# ============================================================
@login_required(login_url="login")
def dashboard(request):
    member = get_member_for_user(request.user)
    has_access = has_membership_access(member)

    is_site_admin = (
        request.user.is_staff or request.user.is_superuser
    )

    # Only approved members and technical administrators
    # can access the private dashboard.
    if not has_access and not is_site_admin:
        messages.info(
            request,
            "The private dashboard is available to approved members. "
            "You can explore the public website and apply for membership.",
        )
        return redirect("root_homepage")

    upcoming_events = Event.objects.filter(
        is_published=True,
        status="upcoming",
        date__gte=timezone.localdate(),
    ).order_by(
        "date",
        "start_time",
    )[:5]

    application = MembershipApplication.objects.filter(
        applicant=request.user,
    ).first()

    appointment = None

    if has_access:
        appointment = CommitteeAppointment.objects.filter(
            member=member,
            is_active=True,
        ).first()

    # Technical administrators can access all existing management areas.
    if is_site_admin:
        permissions = {
            "can_review_applications": True,
            "can_manage_members": True,
            "can_manage_events": True,
            "can_manage_productions": True,
            "can_manage_tasks": True,
            "can_manage_committee": True,
            "can_manage_gallery": True,
            "can_manage_auditions": True,
            "can_review_auditions": True,
            "can_manage_announcements": True,
            "can_view_activity_log": True,
        }

    # Committee members receive only the permissions of their appointment.
    elif appointment is not None:
        authorised_task_positions = {
            "chairperson",
            "vice_chairperson",
            "secretary",
            "organising_secretary",
        }

        permissions = {
            "can_review_applications": appointment.has_permission(
                "review_applications"
            ),
            "can_manage_members": appointment.has_permission(
                "manage_members"
            ),
            "can_manage_events": appointment.has_permission(
                "manage_events"
            ),
            "can_manage_productions": appointment.has_permission(
                "manage_productions"
            ),
            "can_manage_tasks": (
                appointment.position in authorised_task_positions
            ),
            "can_manage_committee": appointment.has_permission(
                "manage_committee"
            ),
            "can_manage_gallery": appointment.has_permission(
                "manage_gallery"
            ),
            "can_manage_auditions": appointment.has_permission(
                "manage_auditions"
            ),
            "can_review_auditions": appointment.has_permission(
                "review_auditions"
            ),
            "can_manage_announcements": appointment.has_permission(
                "manage_announcements"
            ),
            "can_view_activity_log": appointment.has_permission(
                "view_activity_log"
            ),
        }

    else:
        permissions = {
            "can_review_applications": False,
            "can_manage_members": False,
            "can_manage_events": False,
            "can_manage_productions": False,
            "can_manage_tasks": False,
            "can_manage_committee": False,
            "can_manage_gallery": False,
            "can_manage_auditions": False,
            "can_review_auditions": False,
            "can_manage_announcements": False,
            "can_view_activity_log": False,
        }

    context = {
        "upcoming_events": upcoming_events,
        "application": application,
        "member": member,
        "committee_appointment": appointment,
        "is_registered_user": True,
        "is_applicant": (
            application is not None
            and application.status == "pending"
        ),
        "is_membership_approved": (
            application is not None
            and application.status == "approved"
        ),
        "is_active_member": has_access,
        "has_membership_access": has_access,
        "is_committee_member": appointment is not None,
        "is_site_admin": is_site_admin,
        "recent_announcements": Announcement.objects.filter(
            is_published=True,
            publish_at__lte=timezone.now(),
        ).filter(
            Q(expires_at__isnull=True)
            | Q(expires_at__gte=timezone.now())
        ).order_by(
            "-is_pinned",
            "-publish_at",
        )[:4],
        "open_auditions": Audition.objects.filter(
            is_published=True,
            audition_date__gte=timezone.localdate(),
        ).order_by("audition_date")[:4],
        "unread_notification_count": Notification.objects.filter(
            recipient=request.user,
            read_at__isnull=True,
        ).count(),
        "latest_notifications": Notification.objects.filter(
            recipient=request.user
        )[:5],
        "has_open_committee_application": bool(
            member
            and CommitteeApplication.objects.filter(
                member=member,
                status__in=["pending", "shortlisted"],
            ).exists()
        ),
        "my_committee_applications": (
            CommitteeApplication.objects.filter(member=member)
            if member
            else CommitteeApplication.objects.none()
        ),
        **permissions,
    }

    if is_site_admin:
        context.update({
            "total_members": Member.objects.count(),
            "total_events": Event.objects.count(),
            "published_events": Event.objects.filter(
                is_published=True
            ).count(),
            "total_productions": Production.objects.count(),
            "pending_applications": MembershipApplication.objects.filter(
                status="pending"
            ).count(),
        })

    if has_access:
        context["task_count"] = MemberTask.objects.filter(
            member=member,
        ).exclude(
            status="completed",
        ).count()

    return render(
        request,
        "dramaapp/dashboard.html",
        context,
    )


# ============================================================
# M-PESA PAYMENT
# ============================================================

@login_required(login_url="login")
def mpesapayment(request):
    member = get_member_for_user(request.user)

    if member is None or not has_membership_access(member):
        messages.error(
            request,
            "Your membership application must be approved before payment.",
        )

        return redirect("dashboard")

    if member.payment_status in ("paid", "waived"):
        messages.info(
            request,
            "Your membership payment has already been confirmed.",
        )

        return redirect("dashboard")

    return HttpResponse(
        "M-Pesa payments are currently unavailable. "
        "Your membership access remains active because approval "
        "is separate from payment.",
        status=503,
    )


# ============================================================
# MEMBER MANAGEMENT
# ============================================================

@committee_permission_required("manage_members")
def createMember(request):
    if request.method == "POST":
        form = memberForm(request.POST, request.FILES)

        if form.is_valid():
            member = form.save()

            messages.success(
                request,
                f"{member.name} was added successfully.",
            )

            return redirect("readALLmember")
    else:
        form = memberForm()

    return render(
        request,
        "dramaapp/form.html",
        {"form": form},
    )


@committee_permission_required("manage_members")
def readALLmembers(request):
    members = Member.objects.all().select_related("user")
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if query:
        members = members.filter(Q(name__icontains=query) | Q(registrationnumber__icontains=query) | Q(course__icontains=query) | Q(department__icontains=query) | Q(creative_area__icontains=query) | Q(user__email__icontains=query))
    if status in {choice[0] for choice in Member.MEMBERSHIP_STATUS_CHOICES}:
        members = members.filter(membership_status=status)
    return render(request, "dramaapp/members.html", {"members": members, "search_query": query, "selected_status": status, "membership_status_choices": Member.MEMBERSHIP_STATUS_CHOICES})


@committee_permission_required("manage_members")
def export_members_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="jkuat-drama-members.csv"'
    writer = csv.writer(response)
    writer.writerow(["Member ID", "Name", "Applicant Type", "Registration Number", "Course", "Department", "Creative Area", "Email", "Phone", "Membership Status", "Payment Status", "Date Joined"])
    for member in Member.objects.select_related("user").order_by("name"):
        writer.writerow([member.pk, member.name, member.get_applicant_type_display(), member.registrationnumber or "", member.course, member.department, member.creative_area, member.user.email if member.user_id else "", member.phonenumber or "", member.get_membership_status_display(), member.get_payment_status_display(), member.date_joined])
    record_activity(request, "member_export", "Member", "", "Exported the member directory as CSV.")
    return response


@committee_permission_required("manage_members")
def updateMember(request, pk):
    member = get_object_or_404(Member, pk=pk)

    if request.method == "POST":
        form = memberForm(
            request.POST,
            request.FILES,
            instance=member,
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                f"{member.name} was updated successfully.",
            )

            return redirect("readALLmember")
    else:
        form = memberForm(instance=member)

    return render(
        request,
        "dramaapp/update.html",
        {
            "form": form,
            "member": member,
        },
    )


@committee_permission_required("manage_members")
def deleteMember(request, pk):
    member = get_object_or_404(Member, pk=pk)

    if request.method == "POST":
        member.membership_status = "suspended"
        member.save(update_fields=["membership_status", "updated_at"])
        record_activity(request, "member_suspend", "Member", member.pk, f"Suspended membership for: {member.name}")
        CommitteeAppointment.objects.filter(member=member, is_active=True).update(
            is_active=False, end_date=timezone.localdate()
        )
        messages.success(
            request,
            f"{member.name}'s membership was suspended. The member record and task history were preserved.",
        )
        return redirect("readALLmember")

    return render(
        request,
        "dramaapp/delete.html",
        {"member": member},
    )


# ============================================================
# COMMITTEE APPOINTMENT MANAGEMENT
# ============================================================

@login_required(login_url="login")
@committee_permission_required("manage_committee")
def committee_management(request):
    appointments = CommitteeAppointment.objects.select_related("member").order_by(
        "-is_active", "position", "-start_date"
    )
    return render(request, "dramaapp/committee_management.html", {
        "appointments": appointments,
        "active_appointments": appointments.filter(is_active=True),
    })


@login_required(login_url="login")
@committee_permission_required("manage_committee")
def appoint_committee_member(request):
    if request.method == "POST":
        form = CommitteeAppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.is_active = True
            try:
                appointment.save()
                record_activity(request, "committee_appoint", "CommitteeAppointment", appointment.pk, f"Appointed {appointment.member.name} as {appointment.get_position_display()}")
            except IntegrityError:
                messages.error(request, "That member or position already has an active appointment. End the existing appointment first.")
            else:
                messages.success(request, f"{appointment.member.name} was appointed as {appointment.get_position_display()}.")
                return redirect("committee_management")
    else:
        form = CommitteeAppointmentForm(initial={"start_date": timezone.localdate()})
    return render(request, "dramaapp/committee_appointment_form.html", {"form": form})


@login_required(login_url="login")
@committee_permission_required("manage_committee")
def end_committee_appointment(request, pk):
    appointment = get_object_or_404(CommitteeAppointment, pk=pk, is_active=True)
    if request.method == "POST":
        appointment.is_active = False
        appointment.end_date = timezone.localdate()
        appointment.save(update_fields=["is_active", "end_date"])
        record_activity(request, "committee_appointment_end", "CommitteeAppointment", appointment.pk, f"Ended appointment for {appointment.member.name}")
        messages.success(request, "The committee appointment has been ended. The member record was preserved.")
    return redirect("committee_management")


# ============================================================
# PHASE TWO: PROFILE, GALLERY, AUDITIONS, ANNOUNCEMENTS, AUDIT LOG
# ============================================================

def record_activity(request, action, object_type="", object_id="", description=""):
    """Record important management actions without storing sensitive form data."""
    ActivityLog.objects.create(
        actor=request.user if request.user.is_authenticated else None,
        action=action,
        object_type=object_type,
        object_id=str(object_id or ""),
        description=description,
        ip_address=request.META.get("REMOTE_ADDR") or None,
    )


@login_required(login_url="login")
def profile(request):
    member = get_member_for_user(request.user)
    if request.method == "POST":
        user_form = UserProfileForm(request.POST, instance=request.user)
        member_form = MemberProfileForm(request.POST, request.FILES, instance=member) if member else None
        user_valid = user_form.is_valid()
        member_valid = member_form.is_valid() if member_form is not None else True
        if user_valid and member_valid:
            user_form.save()
            if member_form:
                member_form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("profile")
    else:
        user_form = UserProfileForm(instance=request.user)
        member_form = MemberProfileForm(instance=member) if member else None
    return render(request, "dramaapp/profile.html", {
        "user_form": user_form,
        "member_form": member_form,
        "member": member,
    })


# Gallery: public viewing; authorised committee and administrators manage uploads.
def gallery(request):
    images = GalleryImage.objects.filter(is_published=True)
    category = request.GET.get("category", "").strip()
    valid_categories = {choice[0] for choice in GalleryImage.CATEGORY_CHOICES}
    if category in valid_categories:
        images = images.filter(category=category)
    paginator = Paginator(images, 18)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "dramaapp/gallery.html", {
        "page_obj": page_obj,
        "images": page_obj.object_list,
        "categories": GalleryImage.CATEGORY_CHOICES,
        "selected_category": category,
    })


@committee_permission_required("manage_gallery")
def manage_gallery(request):
    images = GalleryImage.objects.all().select_related("uploaded_by")
    return render(request, "dramaapp/manage_gallery.html", {"images": images})


@committee_permission_required("manage_gallery")
def create_gallery_image(request):
    if request.method == "POST":
        form = GalleryImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.uploaded_by = request.user
            image.save()
            record_activity(request, "gallery_upload", "GalleryImage", image.pk, f"Uploaded gallery image: {image.title}")
            messages.success(request, "The image has been added to the gallery.")
            return redirect("manage_gallery")
    else:
        form = GalleryImageForm()
    return render(request, "dramaapp/content_form.html", {"form": form, "heading": "Add gallery image", "cancel_url": "manage_gallery"})


@committee_permission_required("manage_gallery")
def update_gallery_image(request, pk):
    image = get_object_or_404(GalleryImage, pk=pk)
    if request.method == "POST":
        form = GalleryImageForm(request.POST, request.FILES, instance=image)
        if form.is_valid():
            form.save()
            record_activity(request, "gallery_update", "GalleryImage", image.pk, f"Updated gallery image: {image.title}")
            messages.success(request, "Gallery image updated.")
            return redirect("manage_gallery")
    else:
        form = GalleryImageForm(instance=image)
    return render(request, "dramaapp/content_form.html", {"form": form, "heading": "Edit gallery image", "cancel_url": "manage_gallery"})


@committee_permission_required("manage_gallery")
def delete_gallery_image(request, pk):
    image = get_object_or_404(GalleryImage, pk=pk)
    if request.method == "POST":
        title = image.title
        image.delete()
        record_activity(request, "gallery_delete", "GalleryImage", pk, f"Deleted gallery image: {title}")
        messages.success(request, "Gallery image deleted.")
        return redirect("manage_gallery")
    return render(request, "dramaapp/confirm_delete_content.html", {"object": image, "heading": "Delete gallery image?", "cancel_url": "manage_gallery"})


# Public auditions and public application intake.
def auditions(request):
    items = Audition.objects.filter(is_published=True)
    return render(request, "dramaapp/auditions.html", {"auditions": items})


def audition_detail(request, pk):
    audition = get_object_or_404(Audition, pk=pk, is_published=True)
    return render(request, "dramaapp/audition_detail.html", {"audition": audition})


def apply_for_audition(request, pk):
    audition = get_object_or_404(Audition, pk=pk, is_published=True)
    if not audition.applications_open:
        messages.info(request, "Applications for this audition are closed.")
        return redirect("audition_detail", pk=audition.pk)
    if request.method == "POST":
        form = AuditionApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.audition = audition
            try:
                application.save()
            except IntegrityError:
                form.add_error("email", "This email address has already applied for this audition.")
            else:
                record_activity(request, "audition_application", "AuditionApplication", application.pk, f"Received audition application for {audition.title}")
                return render(request, "dramaapp/audition_application_submitted.html", {"application": application, "audition": audition})
    else:
        form = AuditionApplicationForm()
    return render(request, "dramaapp/audition_application_form.html", {"form": form, "audition": audition})


@committee_permission_required("manage_auditions")
def manage_auditions(request):
    items = Audition.objects.all()
    return render(request, "dramaapp/manage_auditions.html", {"auditions": items})


@committee_permission_required("manage_auditions")
def create_audition(request):
    if request.method == "POST":
        form = AuditionForm(request.POST)
        if form.is_valid():
            audition = form.save(commit=False)
            audition.created_by = request.user
            audition.save()
            record_activity(request, "audition_create", "Audition", audition.pk, f"Created audition: {audition.title}")
            messages.success(request, "Audition created.")
            return redirect("manage_auditions")
    else:
        form = AuditionForm()
    return render(request, "dramaapp/content_form.html", {"form": form, "heading": "Create audition", "cancel_url": "manage_auditions"})


@committee_permission_required("manage_auditions")
def update_audition(request, pk):
    audition = get_object_or_404(Audition, pk=pk)
    if request.method == "POST":
        form = AuditionForm(request.POST, instance=audition)
        if form.is_valid():
            form.save()
            record_activity(request, "audition_update", "Audition", audition.pk, f"Updated audition: {audition.title}")
            messages.success(request, "Audition updated.")
            return redirect("manage_auditions")
    else:
        form = AuditionForm(instance=audition)
    return render(request, "dramaapp/content_form.html", {"form": form, "heading": "Edit audition", "cancel_url": "manage_auditions"})


@committee_permission_required("manage_auditions")
def delete_audition(request, pk):
    audition = get_object_or_404(Audition, pk=pk)
    if request.method == "POST":
        title = audition.title
        audition.delete()
        record_activity(request, "audition_delete", "Audition", pk, f"Deleted audition: {title}")
        messages.success(request, "Audition deleted.")
        return redirect("manage_auditions")
    return render(request, "dramaapp/confirm_delete_content.html", {"object": audition, "heading": "Delete audition?", "cancel_url": "manage_auditions"})


@login_required(login_url="login")
@committee_permission_required("review_auditions")
def audition_review_queue(request):
    items = Audition.objects.all().order_by("-audition_date")
    return render(request, "dramaapp/audition_review_queue.html", {"auditions": items})


@login_required(login_url="login")
@committee_permission_required("review_auditions")
def audition_applications(request, pk):
    audition = get_object_or_404(Audition, pk=pk)
    applications = audition.applications.select_related("reviewed_by")
    return render(request, "dramaapp/audition_applications.html", {"audition": audition, "applications": applications})


@login_required(login_url="login")
@committee_permission_required("review_auditions")
def review_audition_application(request, pk):
    application = get_object_or_404(AuditionApplication.objects.select_related("audition"), pk=pk)
    if request.method == "POST":
        form = AuditionApplicationReviewForm(request.POST, instance=application)
        if form.is_valid():
            reviewed = form.save(commit=False)
            reviewed.reviewed_by = request.user
            reviewed.reviewed_at = timezone.now()
            reviewed.save()
            record_activity(request, "audition_application_review", "AuditionApplication", application.pk, f"Reviewed application for {application.audition.title}")
            messages.success(request, "Audition application review saved.")
            return redirect("audition_applications", pk=application.audition_id)
    else:
        form = AuditionApplicationReviewForm(instance=application)
    return render(request, "dramaapp/review_audition_application.html", {"form": form, "application": application})


# Announcements and club news.
def announcements(request):
    now = timezone.now()
    items = Announcement.objects.filter(is_published=True, publish_at__lte=now).filter(
        Q(expires_at__isnull=True) | Q(expires_at__gte=now)
    )
    return render(request, "dramaapp/announcements.html", {"announcements": items})


def announcement_detail(request, slug):
    now = timezone.now()
    item = get_object_or_404(Announcement, slug=slug, is_published=True, publish_at__lte=now)
    if item.expires_at and item.expires_at < now:
        from django.http import Http404
        raise Http404
    return render(request, "dramaapp/announcement_detail.html", {"announcement": item})


def _unique_announcement_slug(title, instance=None):
    base = slugify(title)[:180] or "announcement"
    candidate, suffix = base, 2
    qs = Announcement.objects.all()
    if instance:
        qs = qs.exclude(pk=instance.pk)
    while qs.filter(slug=candidate).exists():
        candidate = f"{base}-{suffix}"
        suffix += 1
    return candidate


@committee_permission_required("manage_announcements")
def manage_announcements(request):
    items = Announcement.objects.all()
    return render(request, "dramaapp/manage_announcements.html", {"announcements": items})


@committee_permission_required("manage_announcements")
def create_announcement(request):
    if request.method == "POST":
        form = AnnouncementForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.slug = _unique_announcement_slug(item.title)
            item.created_by = request.user
            item.save()
            record_activity(request, "announcement_create", "Announcement", item.pk, f"Created announcement: {item.title}")
            messages.success(request, "Announcement created.")
            return redirect("manage_announcements")
    else:
        form = AnnouncementForm()
    return render(request, "dramaapp/content_form.html", {"form": form, "heading": "Create announcement", "cancel_url": "manage_announcements"})


@committee_permission_required("manage_announcements")
def update_announcement(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if request.method == "POST":
        form = AnnouncementForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            item = form.save(commit=False)
            item.slug = _unique_announcement_slug(item.title, item)
            item.save()
            record_activity(request, "announcement_update", "Announcement", item.pk, f"Updated announcement: {item.title}")
            messages.success(request, "Announcement updated.")
            return redirect("manage_announcements")
    else:
        form = AnnouncementForm(instance=item)
    return render(request, "dramaapp/content_form.html", {"form": form, "heading": "Edit announcement", "cancel_url": "manage_announcements"})


@committee_permission_required("manage_announcements")
def delete_announcement(request, pk):
    item = get_object_or_404(Announcement, pk=pk)
    if request.method == "POST":
        title = item.title
        item.delete()
        record_activity(request, "announcement_delete", "Announcement", pk, f"Deleted announcement: {title}")
        messages.success(request, "Announcement deleted.")
        return redirect("manage_announcements")
    return render(request, "dramaapp/confirm_delete_content.html", {"object": item, "heading": "Delete announcement?", "cancel_url": "manage_announcements"})


@login_required(login_url="login")
@committee_permission_required("view_activity_log")
def activity_log(request):
    entries = ActivityLog.objects.select_related("actor")
    page_obj = Paginator(entries, 40).get_page(request.GET.get("page"))
    return render(request, "dramaapp/activity_log.html", {"page_obj": page_obj, "entries": page_obj.object_list})


# ============================================================
# PHASE THREE: MEMBER SERVICES, COMMITTEE CANDIDACY, ATTENDANCE
# ============================================================

def notify_user(user, title, message, category="system", target_url=""):
    if user and user.is_active:
        return Notification.objects.create(recipient=user, title=title, message=message, category=category, target_url=target_url)
    return None


@login_required(login_url="login")
def notifications(request):
    items = Notification.objects.filter(recipient=request.user)
    return render(request, "dramaapp/notifications.html", {"notifications": items, "unread_count": items.filter(read_at__isnull=True).count()})


@login_required(login_url="login")
def mark_notification_read(request, pk):
    if request.method == "POST":
        item = get_object_or_404(Notification, pk=pk, recipient=request.user)
        if item.read_at is None:
            item.read_at = timezone.now()
            item.save(update_fields=["read_at"])
        if item.target_url.startswith("/"):
            return redirect(item.target_url)
    return redirect("notifications")


@login_required(login_url="login")
def committee_application(request):
    member = get_member_for_user(request.user)
    if not has_membership_access(member):
        messages.warning(request, "Only approved members can apply for a committee position.")
        return redirect("dashboard")
    if CommitteeAppointment.objects.filter(member=member, is_active=True).exists():
        messages.info(request, "You already hold an active committee appointment.")
        return redirect("dashboard")
    open_applications = CommitteeApplication.objects.filter(member=member, status__in=["pending", "shortlisted"] )
    if open_applications.exists():
        messages.info(request, "You already have a committee application being considered.")
        return redirect("my_committee_application")
    if request.method == "POST":
        form = CommitteeApplicationForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.member = member
            try:
                item.save()
            except IntegrityError:
                form.add_error(None, "You already have an open application for this position.")
            else:
                reviewers = User.objects.filter(is_staff=True, is_active=True)
                for appointment in CommitteeAppointment.objects.filter(is_active=True).select_related("member__user"):
                    if appointment.has_permission("manage_committee"):
                        if appointment.member.user_id:
                            reviewers = reviewers | User.objects.filter(pk=appointment.member.user_id)
                for reviewer in reviewers.distinct():
                    notify_user(reviewer, "New committee candidacy", f"{member.name} applied for {item.get_position_display()}.", "committee", reverse("committee_application_reviews"))
                notify_user(request.user, "Committee application received", f"Your application for {item.get_position_display()} has been received.", "committee", reverse("my_committee_application"))
                messages.success(request, "Your committee application has been submitted.")
                return redirect("my_committee_application")
    else:
        form = CommitteeApplicationForm()
    return render(request, "dramaapp/committee_application_form.html", {"form": form})


@login_required(login_url="login")
def my_committee_application(request):
    member = get_member_for_user(request.user)
    if not member:
        messages.info(request, "Submit a membership application before applying for committee.")
        return redirect("dashboard")
    items = CommitteeApplication.objects.filter(member=member).select_related("reviewed_by")
    can_apply = not CommitteeAppointment.objects.filter(member=member, is_active=True).exists() and not items.filter(status__in=["pending", "shortlisted"]).exists()
    return render(request, "dramaapp/my_committee_application.html", {"applications": items, "can_apply": can_apply})


@login_required(login_url="login")
@committee_permission_required("manage_committee")
def committee_application_reviews(request):
    items = CommitteeApplication.objects.select_related("member", "member__user").all()
    return render(request, "dramaapp/committee_application_reviews.html", {"applications": items})


@login_required(login_url="login")
@committee_permission_required("manage_committee")
def review_committee_application(request, pk):
    item = get_object_or_404(CommitteeApplication.objects.select_related("member", "member__user"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")
        form = CommitteeApplicationReviewForm(request.POST, instance=item)
        if form.is_valid() and action in {"shortlist", "reject", "approve"} and item.status in {"pending", "shortlisted"}:
            item = form.save(commit=False)
            item.reviewed_by = request.user
            item.reviewed_at = timezone.now()
            if action == "shortlist":
                item.status = "shortlisted"
            elif action == "reject":
                item.status = "rejected"
            else:
                if CommitteeAppointment.objects.filter(member=item.member, is_active=True).exists():
                    messages.error(request, "This member already holds an active committee position.")
                    return redirect("review_committee_application", pk=item.pk)
                try:
                    with transaction.atomic():
                        appointment = CommitteeAppointment(member=item.member, position=item.position, start_date=timezone.localdate(), is_active=True, notes=f"Appointed from committee application #{item.pk}.")
                        appointment.save()
                        item.status = "approved"
                        item.save()
                except IntegrityError:
                    messages.error(request, "That position is already occupied, or this member already has an active appointment. End the existing appointment before appointing.")
                    return redirect("review_committee_application", pk=item.pk)
            if action != "approve":
                item.save()
            record_activity(request, "committee_application_" + action, "CommitteeApplication", item.pk, f"{action.title()} committee application from {item.member.name} for {item.get_position_display()}.")
            if item.member.user_id:
                notify_user(item.member.user, "Committee application updated", f"Your application for {item.get_position_display()} is now {item.get_status_display()}.", "committee", reverse("my_committee_application"))
            messages.success(request, "Committee application review saved.")
            return redirect("committee_application_reviews")
        messages.error(request, "Choose a valid review action for an application still under consideration.")
    else:
        form = CommitteeApplicationReviewForm(instance=item)
    return render(request, "dramaapp/review_committee_application.html", {"application": item, "form": form})


@login_required(login_url="login")
def register_for_event(request, pk):
    if request.method != "POST":
        return redirect("event")
    member = get_member_for_user(request.user)
    event_item = get_object_or_404(Event, pk=pk, is_published=True)
    if not has_membership_access(member):
        messages.warning(request, "Event registration is available to approved members. Apply for membership from your dashboard.")
        return redirect("dashboard")
    if event_item.status not in {"upcoming", "ongoing"} or event_item.date < timezone.localdate():
        messages.info(request, "Registration is not available for this event.")
        return redirect("event")
    existing = EventRegistration.objects.filter(event=event_item, member=member).first()
    if existing and existing.status != "cancelled":
        messages.info(request, "You are already registered for this event.")
        return redirect("event")
    if existing:
        existing.status = "registered"
        existing.checked_in_at = None
        existing.save(update_fields=["status", "checked_in_at"])
        registration = existing
    else:
        registration = EventRegistration.objects.create(event=event_item, member=member, check_in_code=get_random_string(32))
    notify_user(request.user, "Event registration confirmed", f"You are registered for {event_item.title}.", "events", reverse("event"))
    messages.success(request, f"You are registered for {event_item.title}.")
    return redirect("event")


@login_required(login_url="login")
def cancel_event_registration(request, pk):
    if request.method == "POST":
        member = get_member_for_user(request.user)
        registration = get_object_or_404(EventRegistration, event_id=pk, member=member, status="registered")
        registration.status = "cancelled"
        registration.save(update_fields=["status"])
        messages.success(request, "Your event registration has been cancelled.")
    return redirect("event")


@login_required(login_url="login")
@committee_permission_required("manage_events")
def event_attendance(request, pk):
    event_item = get_object_or_404(Event, pk=pk)
    registrations = event_item.registrations.select_related("member", "member__user").exclude(status="cancelled")
    return render(request, "dramaapp/event_attendance.html", {"event": event_item, "registrations": registrations})


@login_required(login_url="login")
@committee_permission_required("manage_events")
def mark_event_attendance(request, registration_pk):
    registration = get_object_or_404(EventRegistration.objects.select_related("event"), pk=registration_pk)
    if request.method == "POST":
        registration.status = "attended"
        registration.checked_in_at = timezone.now()
        registration.checked_in_by = request.user
        registration.save(update_fields=["status", "checked_in_at", "checked_in_by"])
        notify_user(registration.member.user, "Event attendance recorded", f"Your attendance at {registration.event.title} has been recorded.", "events", reverse("event"))
        record_activity(request, "event_checkin", "EventRegistration", registration.pk, f"Checked in {registration.member.name} for {registration.event.title}.")
        messages.success(request, f"Attendance recorded for {registration.member.name}.")
    return redirect("event_attendance", pk=registration.event_id)
