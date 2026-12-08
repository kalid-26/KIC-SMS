
import logging

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.students.models import Student
from apps.students.models.student import Status
from apps.students.services.students.student_guardian_service import (
    StudentGuardianService,
)


logger = logging.getLogger(__name__)


class StudentUpdateService:
    """
    Handles student information updates.

    Responsibilities:
    - Validate the student and updating user.
    - Prevent updates to archived students.
    - Restrict updates to explicitly allowed fields.
    - Validate updated student data.
    - Maintain update audit information.
    - Handle student photo replacement and removal.
    - Synchronize guardian relationships when provided.
    """

    EDITABLE_FIELDS = {
        "first_name",
        "middle_name",
        "last_name",
        "date_of_birth",
        "estimated_age",
        "gender",
        "city",
        "photo",
        "quran_level",
        "classroom",
        "academic_level",
        "program",
    }

    PROTECTED_FIELDS = {
        "id",
        "pk",
        "registration_number",
        "status",
        "archive_reason",
        "archived_at",
        "created_by",
        "created_at",
        "updated_by",
        "updated_at",
        "guardians",
    }

    @staticmethod
    def _validate_updating_user(*, updated_by):
        """Ensure the updating user is a saved authenticated user."""

        if updated_by is None or not getattr(updated_by, "is_authenticated", False):
            raise ValidationError("An authenticated user is required.")

        if not updated_by.pk:
            raise ValidationError("The updating user must be saved.")

    @staticmethod
    def _get_editable_student(*, student):
        """Retrieve the latest student record and reject archived students."""

        if not isinstance(student, Student) or not student.pk:
            raise ValidationError("A valid saved student is required.")

        try:
            student = (
                Student.objects
                .select_for_update()
                .get(pk=student.pk)
            )
        except Student.DoesNotExist:
            raise ValidationError("The requested student does not exist.")

        if student.status != Status.ACTIVE:
            raise ValidationError("Archived students cannot be edited.")

        return student

    @staticmethod
    def _schedule_old_photo_deletion(*, storage, old_photo_name):
        """
        Schedule old photo deletion after a successful database commit.

        This prevents deleting the existing photo if the database
        transaction rolls back.
        """

        if not old_photo_name:
            return

        def delete_old_photo():
            try:
                storage.delete(old_photo_name)
            except Exception:
                logger.exception(
                    "Could not delete old student photo: %s",
                    old_photo_name,
                )

        transaction.on_commit(delete_old_photo)

    @classmethod
    @transaction.atomic
    def update_student(
        cls,
        *,
        student,
        student_data,
        updated_by,
        guardians_data=None,
    ):
        """
        Update student information.

        Args:
            student: Existing Student instance.
            student_data: Dictionary of validated student fields.
            updated_by: Authenticated user performing the update.
            guardians_data: Optional guardian relationship data.

        Returns:
            Updated Student instance.

        Raises:
            ValidationError: If validation or update rules fail.
        """

        # 1. Validate the user.
        cls._validate_updating_user(updated_by=updated_by)

        # 2. Retrieve a fresh editable student instance.
        student = cls._get_editable_student(student=student)

        # 3. Validate incoming data.
        if not isinstance(student_data, dict):
            raise ValidationError("Student data must be a dictionary.")

        # 4. Prevent modification of protected fields.
        protected_fields = cls.PROTECTED_FIELDS.intersection(
            student_data.keys()
        )

        if protected_fields:
            raise ValidationError(
                f"These fields cannot be updated: "
                f"{', '.join(sorted(protected_fields))}."
            )

        # 5. Reject unexpected fields.
        invalid_fields = set(student_data.keys()) - cls.EDITABLE_FIELDS

        if invalid_fields:
            raise ValidationError(
                f"Invalid student fields: "
                f"{', '.join(sorted(invalid_fields))}."
            )

        # 6. Capture the existing photo before modifying the instance.
        old_photo_name = (
            student.photo.name
            if student.photo
            else None
        )

        photo_storage = Student._meta.get_field("photo").storage

        # 7. Apply validated field values.
        for field, value in student_data.items():

            # ClearableFileInput returns False when its clear checkbox
            # is selected. ImageField must receive None instead.
            if field == "photo" and value is False:
                value = None

            setattr(student, field, value)

        # 8. Update audit information.
        student.updated_by = updated_by

        # 9. Run model-level validation.
        student.full_clean()

        # 10. Persist student changes.
        student.save()

        # 11. Schedule old photo deletion if it was replaced or cleared.
        new_photo_name = (
            student.photo.name
            if student.photo
            else None
        )

        if old_photo_name and old_photo_name != new_photo_name:
            cls._schedule_old_photo_deletion(
                storage=photo_storage,
                old_photo_name=old_photo_name,
            )

        # 12. Synchronize guardian relationships when requested.
        if guardians_data is not None:
            StudentGuardianService.sync_guardians(
                student=student,
                guardians_data=guardians_data,
            )

        return student
