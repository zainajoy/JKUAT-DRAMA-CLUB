
from django import forms
from django.forms import ModelForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import (
    Member,
    Event,
    Production,
    MembershipApplication,
    MemberTask,
    CommitteeAppointment,
    GalleryImage,
    Audition,
    AuditionApplication,
    Announcement,
    CommitteeApplication,
)


class memberForm(ModelForm):
    """Safe profile editor: approval, payment and account links stay protected."""
    class Meta:
        model = Member
        fields = [
            "name", "registrationnumber", "course", "department",
            "creative_area", "biography", "photo", "phonenumber",
        ]

    def clean_registrationnumber(self):
        value = (self.cleaned_data.get("registrationnumber") or "").strip()
        if getattr(self.instance, "applicant_type", "student") == "external":
            return None
        return value or None


class CommitteeAppointmentForm(ModelForm):
    class Meta:
        model = CommitteeAppointment
        fields = ["member", "position", "start_date", "end_date", "notes"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if start and end and end < start:
            self.add_error("end_date", "The end date cannot be earlier than the start date.")
        return cleaned

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["member"].queryset = Member.objects.filter(
            membership_status__in=["approved", "active"]
        ).order_by("name")


class eventForm(ModelForm):
    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "poster",
            "date",
            "location",
            "start_time",
            "end_time",
            "status",
            "postponed_to",
            "is_published",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter event title",
            }),
            "description": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": "Describe the event, programme and important details...",
            }),
            "date": forms.DateInput(attrs={
                "type": "date",
            }),
            "location": forms.TextInput(attrs={
                "placeholder": "Enter event venue",
            }),
            "start_time": forms.TimeInput(attrs={
                "type": "time",
            }),
            "end_time": forms.TimeInput(attrs={
                "type": "time",
            }),
            "postponed_to": forms.DateInput(attrs={
                "type": "date",
            }),
        }

        labels = {
            "date": "Original event date",
            "postponed_to": "New postponed date",
            "is_published": "Publish this event",
        }


class ProductionForm(ModelForm):
    class Meta:
        model = Production
        fields = [
            "title",
            "description",
            "category",
            "poster",
            "video_url",
            "production_date",
            "is_published",
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "production_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "video_url": forms.URLInput(
                attrs={"placeholder": "https://youtu.be/..."}
            ),
        }


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email


class MembershipApplicationForm(ModelForm):

    class Meta:
        model = MembershipApplication

        fields = [
            "applicant_type",
            "full_name",
            "email",
            "phone_number",
            "registration_number",
            "course",
            "department",
            "creative_area",
            "reason_for_joining",
        ]

        widgets = {
            "applicant_type": forms.Select(attrs={
                "class": "form-select",
            }),
            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your full name",
            }),
            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your email address",
            }),
            "phone_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 07XXXXXXXX",
            }),
            "registration_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Your JKUAT registration number",
            }),
            "course": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Your course",
            }),
            "department": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Your department",
            }),
            "creative_area": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Acting, Directing, Scriptwriting",
            }),
            "reason_for_joining": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Tell us why you would like to join JKUAT Drama Club...",
            }),
        }

        labels = {
            "applicant_type": "Membership category",
            "full_name": "Full name",
            "email": "Email address",
            "phone_number": "Phone number",
            "registration_number": "JKUAT registration number",
            "course": "Course",
            "department": "Department",
            "creative_area": "Creative area or speciality",
            "reason_for_joining": "Why would you like to join?",
        }

    def clean(self):
        cleaned_data = super().clean()

        applicant_type = cleaned_data.get("applicant_type")

        if applicant_type == "student":
            if not cleaned_data.get("registration_number"):
                self.add_error(
                    "registration_number",
                    "JKUAT students must provide their registration number.",
                )

            if not cleaned_data.get("course"):
                self.add_error(
                    "course",
                    "Please provide your course.",
                )

            if not cleaned_data.get("department"):
                self.add_error(
                    "department",
                    "Please provide your department.",
                )

        elif applicant_type == "external":
            cleaned_data["registration_number"] = ""
            cleaned_data["course"] = ""
            cleaned_data["department"] = ""
            if not cleaned_data.get("creative_area"):
                self.add_error(
                    "creative_area",
                    "Please tell us your creative area or speciality.",
                )

        return cleaned_data


class MemberTaskForm(ModelForm):

    class Meta:
        model = MemberTask

        fields = [
            "member",
            "title",
            "description",
            "priority",
            "due_date",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter task title",
            }),
            "description": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": "Describe the responsibility and expected outcome...",
            }),
            "due_date": forms.DateInput(attrs={
                "type": "date",
            }),
        }

        labels = {
            "member": "Assign to member",
            "title": "Task title",
            "description": "Task description",
            "priority": "Priority",
            "due_date": "Deadline",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["member"].queryset = Member.objects.filter(
            membership_status__in=["approved", "active"]
        ).order_by("name")


class UserProfileForm(forms.ModelForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={"class": "form-control"}))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise forms.ValidationError("This email address is already in use.")
        return email


class MemberProfileForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ["name", "phonenumber", "creative_area", "biography", "photo"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "phonenumber": forms.TextInput(attrs={"class": "form-control"}),
            "creative_area": forms.TextInput(attrs={"class": "form-control"}),
            "biography": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class GalleryImageForm(forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ["title", "image", "category", "description", "captured_on", "is_published"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "captured_on": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and image.size > 10 * 1024 * 1024:
            raise forms.ValidationError("Please upload an image smaller than 10 MB.")
        return image


class AuditionForm(forms.ModelForm):
    class Meta:
        model = Audition
        fields = ["title", "description", "roles_available", "location", "audition_date", "start_time", "end_time", "application_deadline", "contact_email", "is_published"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "roles_available": forms.Textarea(attrs={"rows": 3}),
            "audition_date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
            "application_deadline": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
        }

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("start_time"), cleaned.get("end_time")
        if start and end and end <= start:
            self.add_error("end_time", "The end time must be after the start time.")
        return cleaned


class AuditionApplicationForm(forms.ModelForm):
    class Meta:
        model = AuditionApplication
        fields = ["full_name", "email", "phone_number", "applicant_type", "registration_number", "course", "department", "role_applied_for", "experience", "availability", "motivation", "portfolio_url"]
        widgets = {
            "experience": forms.Textarea(attrs={"rows": 3}),
            "availability": forms.Textarea(attrs={"rows": 3}),
            "motivation": forms.Textarea(attrs={"rows": 4}),
        }

    def clean(self):
        cleaned = super().clean()
        applicant_type = cleaned.get("applicant_type")
        if applicant_type == "student":
            for field in ("registration_number", "course", "department"):
                if not cleaned.get(field):
                    self.add_error(field, "This field is required for JKUAT students.")
        elif applicant_type == "external":
            cleaned["registration_number"] = ""
            cleaned["course"] = ""
            cleaned["department"] = ""
        return cleaned


class AuditionApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = AuditionApplication
        fields = ["status", "review_notes"]
        widgets = {"review_notes": forms.Textarea(attrs={"rows": 4})}


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "summary", "body", "image", "category", "is_published", "is_pinned", "publish_at", "expires_at"]
        widgets = {
            "summary": forms.TextInput(attrs={"maxlength": 280}),
            "body": forms.Textarea(attrs={"rows": 7}),
            "publish_at": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
            "expires_at": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
        }

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("publish_at"), cleaned.get("expires_at")
        if start and end and end <= start:
            self.add_error("expires_at", "Expiry must be after the publication date.")
        return cleaned


class CommitteeApplicationForm(forms.ModelForm):
    class Meta:
        model = CommitteeApplication
        fields = ["position", "statement", "experience"]
        widgets = {
            "statement": forms.Textarea(attrs={"rows": 6, "placeholder": "Describe your vision, strengths and why you are suitable."}),
            "experience": forms.Textarea(attrs={"rows": 4, "placeholder": "Relevant club, leadership, theatre or community experience (optional)."}),
        }


class CommitteeApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = CommitteeApplication
        fields = ["review_notes"]
        widgets = {"review_notes": forms.Textarea(attrs={"rows": 4})}
