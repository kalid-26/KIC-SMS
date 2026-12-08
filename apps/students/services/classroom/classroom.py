
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.students.models import Classroom


class ClassroomService:

    @staticmethod
    @transaction.atomic
    def create_classroom(*, classroom_data):
        """
        Create and validate a new classroom.
        """

        classroom = Classroom(**classroom_data)

        classroom.full_clean()
        classroom.save()

        return classroom

    @staticmethod
    @transaction.atomic
    def update_classroom(*, classroom, classroom_data):
        """
        Update an existing classroom.
        """

        allowed_fields = {
            "name",
            "code",
            "description",
            "is_active",
        }

        for field, value in classroom_data.items():
            if field not in allowed_fields:
                raise ValidationError(
                    f"Updating '{field}' is not allowed."
                )

            setattr(classroom, field, value)

        classroom.full_clean()
        classroom.save()

        return classroom

    @staticmethod
    @transaction.atomic
    def deactivate_classroom(*, classroom):
        """
        Deactivate a classroom without deleting its records.
        """

        if not classroom.is_active:
            return classroom

        classroom.is_active = False
        classroom.save(update_fields=["is_active", "updated_at"])

        return classroom

    @staticmethod
    @transaction.atomic
    def activate_classroom(*, classroom):
        """
        Reactivate a previously deactivated classroom.
        """

        if classroom.is_active:
            return classroom

        classroom.is_active = True
        classroom.save(update_fields=["is_active", "updated_at"])

        return classroom
