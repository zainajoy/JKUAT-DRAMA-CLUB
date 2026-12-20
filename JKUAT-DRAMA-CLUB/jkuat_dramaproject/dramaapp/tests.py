
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import AuditionApplicationForm
from .models import (
    ActivityLog,
    Announcement,
    Audition,
    AuditionApplication,
    CommitteeAppointment,
    Member,
    CommitteeApplication,
    Event,
    EventRegistration,
    Notification,
)


class MemberProtectionTests(TestCase):
    def test_member_form_does_not_expose_protected_fields(self):
        from .forms import memberForm

        self.assertNotIn("membership_status", memberForm().fields)
        self.assertNotIn("payment_status", memberForm().fields)
        self.assertNotIn("user", memberForm().fields)

    def test_external_creative_has_no_student_registration_number(self):
        form = AuditionApplicationForm(data={
            "full_name": "External Artist",
            "email": "artist@example.com",
            "phone_number": "0712345678",
            "applicant_type": "external",
            "registration_number": "SHOULD-BE-CLEARED",
            "course": "Should be cleared",
            "department": "Should be cleared",
            "role_applied_for": "Actor",
            "motivation": "I enjoy theatre.",
        })

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["registration_number"], "")
        self.assertEqual(form.cleaned_data["course"], "")
        self.assertEqual(form.cleaned_data["department"], "")

    def test_suspending_member_preserves_member_and_task_history(self):
        from .models import MemberTask

        user = User.objects.create_user(
            username="member",
            password="StrongPassword123!",
        )
        member = Member.objects.create(
            user=user,
            name="Test Member",
            membership_status="approved",
        )
        task = MemberTask.objects.create(
            member=member,
            title="Prepare props",
            description="Prepare the stage props.",
        )

        member.membership_status = "suspended"
        member.save()

        self.assertTrue(Member.objects.filter(pk=member.pk).exists())
        self.assertTrue(
            MemberTask.objects.filter(pk=task.pk, member=member).exists()
        )

    def test_patron_is_an_available_committee_position(self):
        self.assertIn("patron", dict(CommitteeAppointment.POSITION_CHOICES))


class PhaseTwoFeatureTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="phase-two-admin",
            email="admin@example.com",
            password="StrongPassword123!",
            is_staff=True,
        )
        self.client.force_login(self.user)

    def test_gallery_page_and_management_routes_exist(self):
        self.assertEqual(self.client.get(reverse("gallery")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("manage_gallery")).status_code, 200
        )

    def test_auditions_public_listing_is_available(self):
        response = self.client.get(reverse("auditions"))
        self.assertEqual(response.status_code, 200)

    def test_public_audition_application_is_saved(self):
        audition = Audition.objects.create(
            title="Open Audition",
            description="An open call.",
            audition_date=date.today() + timedelta(days=10),
            is_published=True,
        )

        response = self.client.post(
            reverse("apply_for_audition", args=[audition.pk]),
            {
                "full_name": "Applicant Name",
                "email": "applicant@example.com",
                "phone_number": "0712345678",
                "applicant_type": "external",
                "role_applied_for": "Performer",
                "motivation": "I would love to perform.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            AuditionApplication.objects.filter(
                audition=audition,
                email="applicant@example.com",
            ).exists()
        )

    def test_announcement_public_listing_is_available(self):
        self.assertEqual(
            self.client.get(reverse("announcements")).status_code, 200
        )

    def test_profile_route_is_available_to_signed_in_user(self):
        self.assertEqual(self.client.get(reverse("profile")).status_code, 200)

    def test_password_reset_routes_reverse(self):
        self.assertTrue(reverse("password_reset"))
        self.assertTrue(reverse("password_reset_done"))
        self.assertTrue(reverse("password_reset_complete"))

    def test_activity_log_can_be_viewed_by_site_admin(self):
        ActivityLog.objects.create(
            actor=self.user,
            action="test",
            description="Test audit entry",
        )

        response = self.client.get(reverse("activity_log"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test audit entry")

    def test_membership_approval_grants_access_without_payment(self):
        from .models import MembershipApplication

        applicant = User.objects.create_user(
            username="new-member",
            email="new-member@example.com",
            password="StrongPassword123!",
        )

        application = MembershipApplication.objects.create(
            applicant=applicant,
            applicant_type="external",
            full_name="New Creative",
            email="new-member@example.com",
            phone_number="0712345678",
            creative_area="Acting",
            reason_for_joining="I want to perform.",
            status="pending",
        )

        response = self.client.post(
            reverse("review_membership_application", args=[application.pk]),
            {
                "action": "approve",
                "review_notes": "Approved for testing.",
            },
        )

        self.assertEqual(response.status_code, 302)

        member = Member.objects.get(user=applicant)

        self.assertEqual(member.membership_status, "approved")
        self.assertEqual(member.payment_status, "unpaid")

        self.client.force_login(applicant)

        self.assertEqual(
            self.client.get(reverse("membership_page")).status_code, 200
        )

    def test_task_management_is_limited_to_four_committee_positions(self):
        allowed = {
            "chairperson",
            "vice_chairperson",
            "secretary",
            "organising_secretary",
        }

        task_managers = {
            position
            for position, permissions
            in CommitteeAppointment.DEFAULT_PERMISSIONS.items()
            if permissions.get("manage_tasks")
        }

        self.assertEqual(task_managers, allowed)

    def test_gallery_management_is_not_open_to_ordinary_accounts(self):
        ordinary = User.objects.create_user(
            username="ordinary-user",
            email="ordinary@example.com",
            password="StrongPassword123!",
        )

        self.client.force_login(ordinary)

        response = self.client.get(reverse("manage_gallery"))

        self.assertEqual(response.status_code, 302)

    def test_treasurer_cannot_manage_tasks(self):
        member_user = User.objects.create_user(
            username="treasurer-user",
            password="StrongPassword123!",
        )

        member = Member.objects.create(
            user=member_user,
            name="Treasurer Member",
            membership_status="approved",
        )

        CommitteeAppointment.objects.create(
            member=member,
            position="treasurer",
            start_date=date.today(),
            is_active=True,
        )

        self.client.force_login(member_user)

        response = self.client.get(reverse("task_management"))

        self.assertEqual(response.status_code, 302)

    def test_secretary_can_manage_tasks(self):
        member_user = User.objects.create_user(
            username="secretary-user",
            password="StrongPassword123!",
        )

        member = Member.objects.create(
            user=member_user,
            name="Secretary Member",
            membership_status="approved",
        )

        CommitteeAppointment.objects.create(
            member=member,
            position="secretary",
            start_date=date.today(),
            is_active=True,
        )

        self.client.force_login(member_user)

        response = self.client.get(reverse("task_management"))

        self.assertEqual(response.status_code, 200)

    def test_new_committee_permission_defaults_are_defined(self):
        defaults = CommitteeAppointment.DEFAULT_PERMISSIONS

        self.assertTrue(defaults["chairperson"]["manage_gallery"])
        self.assertTrue(
            defaults["social_media_officer"]["manage_announcements"]
        )
        self.assertTrue(
            defaults["organising_secretary"]["manage_auditions"]
        )


class PhaseThreeMemberServicesTests(TestCase):
    def make_member(self, username, name):
        user = User.objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="StrongPassword123!",
        )

        member = Member.objects.create(
            user=user,
            name=name,
            membership_status="approved",
            applicant_type="external",
            creative_area="Acting",
        )

        return user, member

    def test_committee_application_requires_approved_membership(self):
        user = User.objects.create_user(
            username="visitor",
            password="StrongPassword123!",
        )

        self.client.force_login(user)

        response = self.client.get(reverse("committee_application"))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(CommitteeApplication.objects.exists())

    def test_approved_member_can_submit_committee_application(self):
        user, member = self.make_member(
            "candidate",
            "Candidate Member",
        )

        self.client.force_login(user)

        response = self.client.post(
            reverse("committee_application"),
            {
                "position": "director",
                "statement": "I have a clear creative vision for the club.",
                "experience": "I have directed student productions.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            CommitteeApplication.objects.filter(
                member=member,
                position="director",
                status="pending",
            ).exists()
        )

    def test_committee_approval_creates_real_appointment(self):
        chair_user, chair_member = self.make_member(
            "chair",
            "Chairperson",
        )

        CommitteeAppointment.objects.create(
            member=chair_member,
            position="chairperson",
            start_date=date.today(),
            is_active=True,
        )

        candidate_user, candidate_member = self.make_member(
            "candidate2",
            "Candidate Two",
        )

        application = CommitteeApplication.objects.create(
            member=candidate_member,
            position="director",
            statement="I can lead productions.",
        )

        self.client.force_login(chair_user)

        response = self.client.post(
            reverse("review_committee_application", args=[application.pk]),
            {
                "action": "approve",
                "review_notes": "Approved.",
            },
        )

        self.assertEqual(response.status_code, 302)

        application.refresh_from_db()

        self.assertEqual(application.status, "approved")
        self.assertTrue(
            CommitteeAppointment.objects.filter(
                member=candidate_member,
                position="director",
                is_active=True,
            ).exists()
        )
        self.assertTrue(
            Notification.objects.filter(
                recipient=candidate_user,
                category="committee",
            ).exists()
        )

    def test_ordinary_member_cannot_review_committee_candidacies(self):
        user, member = self.make_member(
            "ordinary",
            "Ordinary Member",
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse("committee_application_reviews")
        )

        self.assertEqual(response.status_code, 302)

    def test_notification_inbox_only_shows_current_users_notifications(self):
        user, _ = self.make_member(
            "notified",
            "Notified Member",
        )

        other, _ = self.make_member(
            "other",
            "Other Member",
        )

        Notification.objects.create(
            recipient=user,
            title="My update",
            message="Private update.",
        )

        Notification.objects.create(
            recipient=other,
            title="Other update",
            message="Not yours.",
        )

        self.client.force_login(user)

        response = self.client.get(reverse("notifications"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "My update")
        self.assertNotContains(response, "Other update")

    def test_approved_member_can_register_for_future_event(self):
        user, member = self.make_member(
            "attendee",
            "Event Attendee",
        )

        event = Event.objects.create(
            title="Club Showcase",
            description="Showcase.",
            date=date.today() + timedelta(days=7),
            location="JKUAT",
            status="upcoming",
            is_published=True,
        )

        self.client.force_login(user)

        response = self.client.post(
            reverse("register_for_event", args=[event.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            EventRegistration.objects.filter(
                event=event,
                member=member,
                status="registered",
            ).exists()
        )

    def test_event_registration_requires_approved_membership(self):
        user = User.objects.create_user(
            username="unapproved",
            password="StrongPassword123!",
        )

        event = Event.objects.create(
            title="Public Show",
            description="Show.",
            date=date.today() + timedelta(days=7),
            location="JKUAT",
            is_published=True,
        )

        self.client.force_login(user)

        response = self.client.post(
            reverse("register_for_event", args=[event.pk])
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(EventRegistration.objects.exists())

    def test_event_manager_can_mark_attendance(self):
        organiser_user, organiser_member = self.make_member(
            "organiser",
            "Organising Secretary",
        )

        CommitteeAppointment.objects.create(
            member=organiser_member,
            position="organising_secretary",
            start_date=date.today(),
            is_active=True,
        )

        attendee_user, attendee_member = self.make_member(
            "attendee2",
            "Attendee Two",
        )

        event = Event.objects.create(
            title="Workshop",
            description="Workshop.",
            date=date.today() + timedelta(days=3),
            location="JKUAT",
            is_published=True,
        )

        registration = EventRegistration.objects.create(
            event=event,
            member=attendee_member,
            check_in_code="check-in-test-code-0001",
        )

        self.client.force_login(organiser_user)

        response = self.client.post(
            reverse("mark_event_attendance", args=[registration.pk])
        )

        self.assertEqual(response.status_code, 302)

        registration.refresh_from_db()

        self.assertEqual(registration.status, "attended")
        self.assertIsNotNone(registration.checked_in_at)

    def test_signup_creates_account_and_redirects_to_public_website(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "new-account",
                "email": "new-account@example.com",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("root_homepage"))
        self.assertTrue(
            User.objects.filter(username="new-account").exists()
        )
