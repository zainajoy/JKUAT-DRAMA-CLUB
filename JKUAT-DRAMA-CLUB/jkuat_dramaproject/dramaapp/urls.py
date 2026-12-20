
from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy

from . import views


urlpatterns = [
    # PUBLIC WEBSITE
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
    path("gallery/", views.gallery, name="gallery"),
    path("auditions/", views.auditions, name="auditions"),
    path("auditions/<int:pk>/", views.audition_detail, name="audition_detail"),
    path("auditions/<int:pk>/apply/", views.apply_for_audition, name="apply_for_audition"),
    path("announcements/", views.announcements, name="announcements"),
    path("announcements/<slug:slug>/", views.announcement_detail, name="announcement_detail"),

    # PRODUCTION MANAGEMENT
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

    # GALLERY MANAGEMENT
    path("gallery/manage/", views.manage_gallery, name="manage_gallery"),
    path("gallery/add/", views.create_gallery_image, name="create_gallery_image"),
    path("gallery/<int:pk>/edit/", views.update_gallery_image, name="update_gallery_image"),
    path("gallery/<int:pk>/delete/", views.delete_gallery_image, name="delete_gallery_image"),

    # AUDITION MANAGEMENT AND APPLICATION REVIEW
    path("committee/auditions/", views.manage_auditions, name="manage_auditions"),
    path("committee/auditions/add/", views.create_audition, name="create_audition"),
    path("committee/auditions/<int:pk>/edit/", views.update_audition, name="update_audition"),
    path("committee/auditions/<int:pk>/delete/", views.delete_audition, name="delete_audition"),
    path("committee/audition-reviews/", views.audition_review_queue, name="audition_review_queue"),
    path("committee/auditions/<int:pk>/applications/", views.audition_applications, name="audition_applications"),
    path("committee/audition-applications/<int:pk>/review/", views.review_audition_application, name="review_audition_application"),

    # ANNOUNCEMENT MANAGEMENT
    path("committee/announcements/", views.manage_announcements, name="manage_announcements"),
    path("committee/announcements/add/", views.create_announcement, name="create_announcement"),
    path("committee/announcements/<int:pk>/edit/", views.update_announcement, name="update_announcement"),
    path("committee/announcements/<int:pk>/delete/", views.delete_announcement, name="delete_announcement"),
    path("committee/activity-log/", views.activity_log, name="activity_log"),

    # DASHBOARD
    path("dashboard", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),

    # AUTHENTICATION
 
    path(
    "login/",
    auth_views.LoginView.as_view(
        template_name="dramaapp/login.html",
        next_page="root_homepage",
        redirect_authenticated_user=True,
    ),
    name="login",
    ),

    path("signup", views.signup, name="signup"),
    path(
    "logout/",
    auth_views.LogoutView.as_view(next_page="landing"),
    name="logout",
    ),
    path("password-reset/", auth_views.PasswordResetView.as_view(
        template_name="dramaapp/password_reset_form.html",
        email_template_name="dramaapp/password_reset_email.html",
        subject_template_name="dramaapp/password_reset_subject.txt",
        success_url=reverse_lazy("password_reset_done"),
    ), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(
        template_name="dramaapp/password_reset_done.html"
    ), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="dramaapp/password_reset_confirm.html",
        success_url=reverse_lazy("password_reset_complete"),
    ), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(
        template_name="dramaapp/password_reset_complete.html"
    ), name="password_reset_complete"),
    path("password-change/", auth_views.PasswordChangeView.as_view(
        template_name="dramaapp/password_change_form.html",
        success_url=reverse_lazy("password_change_done"),
    ), name="password_change"),
    path("password-change/done/", auth_views.PasswordChangeDoneView.as_view(
        template_name="dramaapp/password_change_done.html"
    ), name="password_change_done"),

    # MEMBERSHIP APPLICATIONS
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
    path(
        "committee/applications/",
        views.membership_applications_review,
        name="membership_applications_review",
    ),
    path(
        "committee/applications/<int:pk>/",
        views.review_membership_application,
        name="review_membership_application",
    ),

    # PRIVATE MEMBERSHIP PAGE
    path(
        "membership/",
        views.membership_page,
        name="membership_page",
    ),

    # COMMITTEE APPOINTMENTS
    path("committee/", views.committee_management, name="committee_management"),
    path("committee/appoint/", views.appoint_committee_member, name="appoint_committee_member"),
    path("committee/appointments/<int:pk>/end/", views.end_committee_appointment, name="end_committee_appointment"),

    # MEMBER TASKS
    path(
        "membership/tasks/",
        views.my_tasks,
        name="my_tasks",
    ),
    path(
        "membership/tasks/<int:pk>/update/",
        views.update_task_status,
        name="update_task_status",
    ),

    # COMMITTEE TASK MANAGEMENT
    path(
        "committee/tasks/",
        views.task_management,
        name="task_management",
    ),
    path(
        "committee/tasks/create/",
        views.create_task,
        name="create_task",
    ),

    # MEMBER MANAGEMENT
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
    path("committee/members/export/", views.export_members_csv, name="export_members_csv"),
    path(
        "updatemember/<int:pk>/",
        views.updateMember,
        name="updatemember",
    ),
    path(
        "deletemember/<int:pk>/",
        views.deleteMember,
        name="deletemember",
    ),

    # EVENT MANAGEMENT
    path(
        "create-event",
        views.createEvent,
        name="createevent",
    ),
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


    # MEMBER NOTIFICATIONS
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/<int:pk>/read/", views.mark_notification_read, name="mark_notification_read"),

    # COMMITTEE CANDIDACY AND APPOINTMENT WORKFLOW
    path("committee/apply/", views.committee_application, name="committee_application"),
    path("committee/my-application/", views.my_committee_application, name="my_committee_application"),
    path("committee/candidacies/", views.committee_application_reviews, name="committee_application_reviews"),
    path("committee/candidacies/<int:pk>/review/", views.review_committee_application, name="review_committee_application"),

    # EVENT REGISTRATION AND ATTENDANCE
    path("events/<int:pk>/register/", views.register_for_event, name="register_for_event"),
    path("events/<int:pk>/cancel-registration/", views.cancel_event_registration, name="cancel_event_registration"),
    path("committee/events/<int:pk>/attendance/", views.event_attendance, name="event_attendance"),
    path("committee/event-registrations/<int:registration_pk>/check-in/", views.mark_event_attendance, name="mark_event_attendance"),

    # M-PESA
    path(
        "mpesapayment",
        views.mpesapayment,
        name="mpesapayment",
    ),
]
