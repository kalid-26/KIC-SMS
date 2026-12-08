
from django import forms

from apps.students.models import Classroom


class ClassroomForm(forms.ModelForm):

    class Meta:
        model = Classroom
        fields = [
            "name",
            "code",
            "description",
            "is_active",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter classroom name",
            }),
            "code": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Optional classroom code",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Enter classroom description",
            }),
            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError("Classroom name is required.")

        return name

    def clean_code(self):
        code = self.cleaned_data.get("code", "") or " "
        code = code.strip()

        return code or None
