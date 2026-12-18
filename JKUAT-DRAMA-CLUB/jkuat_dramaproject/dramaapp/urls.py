
from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [
    # ==========================================
    # PUBLIC WEBSITE
    # ==========================================

    path("homepage", views.homepage, name="homepage"),
    path("home", views.home, name="home"),
    path("productions", views.productions, name="productions"),

    path(
        "productions/<int:pk>/",
        views.production_detail,
        name="production_detail",
    ),

    path("event", views.event, name="event"),
    path("contacts", views.contacts, name="contacts"),
    path("gallery", views.gallery, name="gallery"),

    # ==========================================
    # PRODUCTION MANAGEMENT
    # ==========================================

    path(
        "productions/manage/",
        views.manage_productions,
        name="manage_productions",
    ),

    path(
        "productions/add/",
        views.create_production,
        name="create_production",
    ),

    path(
        "productions/<int:pk>/edit/",
        views.update_production,
        name="update_production",
    ),

    path(
        "productions/<int:pk>/delete/",
        views.delete_production,
        name="delete_production",
    ),

    # ==========================================
    # DASHBOARD
    # ==========================================

    path("dashboard", views.dashboard, name="dashboard"),

    # ==========================================
    # AUTHENTICATION
    # ==========================================

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="dramaapp/login.html"
        ),
        name="login",
    ),

    path("signup", views.signup, name="signup"),

    path(
        "logout",
        auth_views.LogoutView.as_view(next_page="login"),
        name="logout",
    ),

    # ==========================================
    # MEMBERSHIP APPLICATIONS
    # ==========================================

    path(
        "membership/apply/",
        views.membership_application,
        name="membership_application",
    ),

    path(
        "membership/submitted/",
        views.membership_application_submitted,
        name="membership_application_submitted",
    ),

    # ==========================================
    # MEMBER MANAGEMENT
    # ==========================================

    path(
        "create-member",
        views.createMember,
        name="createmember",
    ),

    path(
        "read-ALLmember",
        views.readALLmembers,
        name="readALLmember",
    ),

    path(
        "updatemember/<path:pk>/",
        views.updateMember,
        name="updatemember",
    ),

    path(
        "deletemember/<path:pk>/",
        views.deleteMember,
        name="deletemember",
    ),

    # ==========================================
    # EVENT MANAGEMENT
    # ==========================================

    path("create-event", views.createEvent, name="createevent"),

    path(
        "read-ALLevent",
        views.readALLevent,
        name="readALLevent",
    ),

    path(
        "update-event/<int:pk>/",
        views.updateEvent,
        name="updateevent",
    ),

    path(
        "delete-event/<int:pk>/",
        views.deleteEvent,
        name="deleteevent",
    ),

    # ==========================================
    # M-PESA (TEMPORARILY DISABLED)
    # ==========================================

    path(
        "mpesapayment",
        views.mpesapayment,
        name="mpesapayment",
    ),
]
