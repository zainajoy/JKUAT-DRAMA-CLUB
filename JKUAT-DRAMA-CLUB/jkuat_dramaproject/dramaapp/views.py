
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Case, When, Value, IntegerField
from django.utils import timezone

from .models import (
    Member,
    Event,
    Production,
    MembershipApplication,
)

from .forms import (
    memberForm,
    eventForm,
    ProductionForm,
    SignUpForm,
    MembershipApplicationForm,
)


# ==========================================
# PUBLIC WEBSITE PAGES
# ==========================================

def homepage(request):
    return render(request, "dramaapp/homepage.html")


def home(request):
    members = Member.objects.all()
    return render(request, "dramaapp/home.html", {"member": members})


def contacts(request):
    return render(request, "dramaapp/contacts.html")


def productions(request):
    production_list = Production.objects.filter(is_published=True)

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

    return render(
        request,
        "dramaapp/event.html",
        {"events": events},
    )


def gallery(request):
    return render(request, "dramaapp/gallery.html")


# ==========================================
# PRODUCTION MANAGEMENT
# ==========================================

@staff_member_required(login_url="login")
def manage_productions(request):
    production_list = Production.objects.all().order_by("-production_date")

    return render(
        request,
        "dramaapp/manage_productions.html",
        {"productions": production_list},
    )


@staff_member_required(login_url="login")
def create_production(request):
    if request.method == "POST":
        form = ProductionForm(request.POST, request.FILES)

        if form.is_valid():
            production = form.save()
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


@staff_member_required(login_url="login")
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


@staff_member_required(login_url="login")
def delete_production(request, pk):
    production = get_object_or_404(Production, pk=pk)

    if request.method == "POST":
        production_title = production.title
        production.delete()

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


# ==========================================
# EVENT MANAGEMENT
# ==========================================

@staff_member_required(login_url="login")
def createEvent(request):
    if request.method == "POST":
        form = eventForm(request.POST, request.FILES)

        if form.is_valid():
            event_item = form.save()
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


@staff_member_required(login_url="login")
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


@staff_member_required(login_url="login")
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


@staff_member_required(login_url="login")
def deleteEvent(request, pk):
    event_item = get_object_or_404(Event, pk=pk)

    if request.method == "POST":
        event_title = event_item.title
        event_item.delete()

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


# ==========================================
# AUTHENTICATION
# ==========================================

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your account has been created successfully.",
            )
            return redirect("login")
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


# ==========================================
# MEMBERSHIP APPLICATIONS
# ==========================================

@login_required(login_url="login")
def membership_application(request):

    existing_application = MembershipApplication.objects.filter(
        applicant=request.user,
        status__in=["pending", "approved"],
    ).first()

    if existing_application:
        messages.info(
            request,
            "You already have a pending or approved membership application.",
        )
        return redirect("dashboard")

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

            messages.success(
                request,
                "Your membership application has been submitted successfully. "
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
    return render(
        request,
        "dramaapp/membership_application_submitted.html",
    )


# ==========================================
# MEMBER AND COMMITTEE DASHBOARD
# ==========================================

@login_required(login_url="login")
def dashboard(request):
    upcoming_events = Event.objects.filter(
        is_published=True,
        status="upcoming",
        date__gte=timezone.localdate(),
    ).order_by("date", "start_time")[:5]

    context = {
        "upcoming_events": upcoming_events,
    }

    if request.user.is_staff:
        context.update({
            "total_members": Member.objects.count(),
            "total_events": Event.objects.count(),
            "published_events": Event.objects.filter(
                is_published=True
            ).count(),
            "total_productions": Production.objects.count(),
        })

    return render(
        request,
        "dramaapp/dashboard.html",
        context,
    )


# ==========================================
# M-PESA PAYMENT
# ==========================================

def mpesapayment(request):
    return HttpResponse(
        "M-Pesa payments are currently unavailable.",
        status=503,
    )


# ==========================================
# MEMBER MANAGEMENT
# ==========================================

@staff_member_required(login_url="login")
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


@staff_member_required(login_url="login")
def readALLmembers(request):
    members = Member.objects.all()

    return render(
        request,
        "dramaapp/members.html",
        {"members": members},
    )


@staff_member_required(login_url="login")
def updateMember(request, pk):
    member = get_object_or_404(
        Member,
        registrationnumber=pk,
    )

    if request.method == "POST":
        form = memberForm(
            request.POST,
            request.FILES,
            instance=member,
        )

        form.fields["registrationnumber"].disabled = True

        if form.is_valid():
            form.save()

            messages.success(
                request,
                f"{member.name} was updated successfully.",
            )

            return redirect("readALLmember")

    else:
        form = memberForm(instance=member)
        form.fields["registrationnumber"].disabled = True

    return render(
        request,
        "dramaapp/update.html",
        {
            "form": form,
            "member": member,
        },
    )


@staff_member_required(login_url="login")
def deleteMember(request, pk):
    member = get_object_or_404(
        Member,
        registrationnumber=pk,
    )

    if request.method == "POST":
        member_name = member.name
        member.delete()

        messages.success(
            request,
            f"{member_name} was deleted successfully.",
        )
        return redirect("readALLmember")

    return render(
        request,
        "dramaapp/delete.html",
        {"member": member},
    )
