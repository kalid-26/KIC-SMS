from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q

from apps.students.models import Guardian, StudentGuardian

class GuardianService:

    @staticmethod
    def find_by_phone(phone):
        """
        Find guardians using their primary or secondary phone number.
        """

        if not isinstance(phone, str) or not phone.strip():
            raise ValidationError("A valid phone number is required.")

        phone = phone.strip()

        return Guardian.objects.filter(
            Q(primary_phone__iexact=phone)
            | Q(secondary_phone__iexact=phone)
        ).distinct()

    @staticmethod
    @transaction.atomic
    def create_guardian(**guardian_data):
        """
        Create a guardian independently of student registration.
        """

        guardian = Guardian(**guardian_data)

        guardian.full_clean()
        guardian.save()

        return guardian

    @staticmethod
    @transaction.atomic
    def attach_to_student(student, guardian, relationship):
        """
        Connect an existing guardian to an existing student.
        """

        if not isinstance(student, StudentGuardian._meta.get_field("student").remote_field.model):
            raise ValidationError("A valid student is required.")

        if not isinstance(guardian, Guardian):
            raise ValidationError("A valid guardian is required.")

        if student.pk is None:
            raise ValidationError("Student must be saved first.")

        if guardian.pk is None:
            raise ValidationError("Guardian must be saved first.")

        student_guardian = StudentGuardian(
            student=student,
            guardian=guardian,
            relationship=relationship,
        )

        student_guardian.full_clean()
        student_guardian.save()

        return student_guardian


    
    @staticmethod
    @transaction.atomic
    def update_guardian(guardian, **guardian_data):
        """
        Update a guardian's personal information.

        Student relationships are managed separately.
        """

        if not isinstance(guardian, Guardian):
            raise ValidationError("A valid guardian is required.")

        if guardian.pk is None:
            raise ValidationError("Guardian must be saved first.")

        if not Guardian.objects.filter(pk=guardian.pk).exists():
            raise ValidationError("Guardian does not exist.")

        allowed_fields = {
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "primary_phone",
            "secondary_phone",
            "photo",
        }

        invalid_fields = set(guardian_data.keys()) - allowed_fields

        if invalid_fields:
            raise ValidationError(
                f"Invalid guardian fields: {', '.join(sorted(invalid_fields))}"
            )

        for field, value in guardian_data.items():
            setattr(guardian, field, value)

        guardian.full_clean()
        guardian.save()

        return guardian
