
from django import forms
from django.forms import ModelForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import (
    Member,
    Event,
    Production,
    MembershipApplication,
)


class memberForm(ModelForm):
    class Meta:
        model = Member
        fields = "__all__"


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
            if not cleaned_data.get("creative_area"):
                self.add_error(
                    "creative_area",
                    "Please tell us your creative area or speciality.",
                )

        return cleaned_data
