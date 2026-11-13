
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.students.models import (
    Student,
    Guardian,
    StudentGuardian,
)


class StudentGuardianService:

    @staticmethod
    @transaction.atomic
    def attach_guardian(*, student, guardian, relationship):
        """
        Connect an existing guardian to an existing student.
        """

        if not isinstance(student, Student) or student.pk is None:
            raise ValidationError(
                "A valid saved student is required."
            )

        if not isinstance(guardian, Guardian) or guardian.pk is None:
            raise ValidationError(
                "A valid saved guardian is required."
            )

        student_guardian = StudentGuardian(
            student=student,
            guardian=guardian,
            relationship=relationship,
        )

        # Validate relationship choices and model constraints.
        student_guardian.full_clean()
        student_guardian.save()

        return student_guardian

    @staticmethod
    def get_student_guardians(*, student):
        """
        Retrieve all guardians connected to a student.
        """

        if not isinstance(student, Student) or student.pk is None:
            raise ValidationError(
                "A valid saved student is required."
            )

        return (
            StudentGuardian.objects
            .filter(student=student)
            .select_related("guardian")
            .order_by("id")
        )
