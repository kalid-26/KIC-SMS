
from django import forms

from apps.students.models import QuranLevel


class QuranLevelForm(forms.ModelForm):

    class Meta:
        model = QuranLevel

        fields = [
            "name",
            "description",
            "order",
            "is_active",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter Quran level name",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Enter description",
            }),

            "order": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter display order",
                "min": 1,
            }),

            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError(
                "Quran level name is required."
            )

        return name

    def clean_description(self):
        return self.cleaned_data.get("description", "").strip()
