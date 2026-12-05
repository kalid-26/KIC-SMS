from django import forms
from apps.students.models import Guardian
from apps.students.choices import GuardianRelationshipChoices

class GuardianRegistrationForm(forms.ModelForm):

    relationship = forms.ChoiceField(
        choices=GuardianRelationshipChoices.choices,
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )

    class Meta:
        model = Guardian
        fields = [
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "primary_phone",
            "secondary_phone",
            "photo",
        ]

        widgets = {
            "first_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter first name",
            }),
            "middle_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter middle name",
            }),
            "last_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter last name",
            }),
            "gender": forms.Select(attrs={
                "class": "form-select",
            }),
            "primary_phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Primary phone number",
            }),
            "secondary_phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Secondary phone number",
            }),
            "photo": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
        }
