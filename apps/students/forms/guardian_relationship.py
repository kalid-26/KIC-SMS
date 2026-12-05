
from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseFormSet, formset_factory

from apps.students.models import Guardian
from apps.students.choices import GuardianRelationshipChoices

class GuardianRelationshipForm(forms.Form):
    guardian = forms.ModelChoiceField(
        queryset=Guardian.objects.none(),
        empty_label="Select a guardian",
        widget=forms.Select(
            attrs={"class": "form-control"}
        ),
    )

    relationship = forms.ChoiceField(
        choices=GuardianRelationshipChoices.choices,
        widget=forms.Select(
            attrs={"class": "form-control"}
        ),
    )

    def __init__(self, *args, guardian_queryset=None, **kwargs):
        super().__init__(*args, **kwargs)

        if guardian_queryset is not None:
            self.fields["guardian"].queryset = guardian_queryset

class BaseGuardianRelationshipFormSet(BaseFormSet):
    def clean(self):
        super().clean()

        if any(self.errors):
            return

        active_guardians = []

        for form in self.forms:
            data = getattr(form, "cleaned_data", {})

            if not data or data.get("DELETE"):
                continue

            guardian = data.get("guardian")

            if guardian:
                active_guardians.append(guardian.pk)

        if not active_guardians:
            raise ValidationError(
                "A student must have at least one guardian."
            )

        if len(active_guardians) != len(set(active_guardians)):
            raise ValidationError(
                "The same guardian cannot be linked more than once."
            )

GuardianRelationshipFormSet = formset_factory(
    GuardianRelationshipForm,
    formset=BaseGuardianRelationshipFormSet,
    extra=1,
    can_delete=True,
)