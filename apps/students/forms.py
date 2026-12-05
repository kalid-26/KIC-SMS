from datetime import date
from django import forms
from django.core.exceptions import ValidationError

from apps.students.choices import (
    GenderChoices,
    GuardianRelationshipChoices,
    AcademicLevelChoices,
    ProgramChoices,
)
from apps.students.models import QuranLevel, Classroom


class StudentRegistrationForm(forms.Form):

    # ==========================================
    # STUDENT INFORMATION
    # ==========================================

    first_name = forms.CharField(
        max_length=100,
        strip=True,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Enter first name",
        }),
    )

    middle_name = forms.CharField(
        max_length=100,
        required=False,
        strip=True,
    )

    last_name = forms.CharField(
        max_length=100,
        strip=True,
    )

    gender = forms.ChoiceField(
        choices=GenderChoices.choices,
    )

    city = forms.CharField(
        max_length=100,
        strip=True,
    )

    date_of_birth = forms.DateField(
        required=False,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={
            "type": "date",
        }),
        error_messages={
            "invalid": "Enter a valid date of birth.",
        },
    )

    estimated_age = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=120,
        error_messages={
            "min_value": "Age must be greater than zero.",
            "max_value": "Please enter a valid age.",
            "invalid": "Enter a valid age.",
        },
    )

    photo = forms.ImageField(
        required=False,
    )

    # ==========================================
    # GUARDIAN INFORMATION
    # ==========================================

    guardian_first_name = forms.CharField(
        max_length=100,
        strip=True,
    )

    guardian_middle_name = forms.CharField(
        max_length=100,
        required=False,
        strip=True,
    )

    guardian_last_name = forms.CharField(
        max_length=100,
        strip=True,
    )

    guardian_gender = forms.ChoiceField(
        choices=GenderChoices.choices,
    )

    relationship = forms.ChoiceField(
        choices=GuardianRelationshipChoices.choices,
    )

    primary_phone = forms.CharField(
        max_length=20,
        strip=True,
    )

    secondary_phone = forms.CharField(
        max_length=20,
        required=False,
        strip=True,
    )

    guardian_photo = forms.ImageField(
        required=False,
    )

    # ==========================================
    # ACADEMIC INFORMATION
    # ==========================================

    quran_level = forms.ModelChoiceField(
        queryset=QuranLevel.objects.filter(is_active=True),
        empty_label="Select Quran level",
    )

    classroom = forms.ModelChoiceField(
        queryset=Classroom.objects.filter(is_active=True),
        empty_label="Select classroom",
    )

    academic_level = forms.ChoiceField(
        choices=AcademicLevelChoices.choices,
    )

    program = forms.ChoiceField(
        choices=ProgramChoices.choices,
    )

    # ==========================================
    # CROSS-FIELD VALIDATION
    # ==========================================

    def clean(self):
        cleaned_data = super().clean()

        date_of_birth = cleaned_data.get("date_of_birth")
        estimated_age = cleaned_data.get("estimated_age")

        if date_of_birth and estimated_age:
            self.add_error(
                "estimated_age",
                "Provide either date of birth or estimated age, not both.",
            )

        elif not date_of_birth and not estimated_age:
            self.add_error(
                "date_of_birth",
                "Provide a date of birth or an estimated age.",
            )

        if date_of_birth and date_of_birth > date.today():
            self.add_error(
                "date_of_birth",
                "Date of birth cannot be in the future.",
            )

        return cleaned_data