from django import forms
from apps.students.models import Student, Classroom, QuranLevel

class StudentRegistrationForm(forms.ModelForm):

    class Meta:
        model = Student
        fields = [
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "city",
            "date_of_birth",
            "estimated_age",
            "photo",
            "quran_level",
            "classroom",
            "academic_level",
            "program",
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
            "city": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter city",
            }),
            "date_of_birth": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
            "estimated_age": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Enter estimated age",
                "min": 1,
            }),
            "photo": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
            "quran_level": forms.Select(attrs={
                "class": "form-select",
            }),
            "classroom": forms.Select(attrs={
                "class": "form-select",
            }),
            "academic_level": forms.Select(attrs={
                "class": "form-select",
            }),
            "program": forms.Select(attrs={
                "class": "form-select",
            }),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["classroom"].queryset = Classroom.objects.filter(
            is_active=True
        ).order_by("name")
        
        self.fields["quran_level"].queryset = QuranLevel.objects.filter(
            is_active=True
        ).order_by("order")