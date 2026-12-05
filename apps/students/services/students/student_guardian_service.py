
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.students.models import (
    Student,
    Guardian,
    StudentGuardian,
)
from apps.students.models.student import Status


class StudentGuardianService:
    """
    Manages relationships between students and guardians.

    This service never creates, edits, or deletes guardian personal
    information. It only manages StudentGuardian records.
    """

    @staticmethod
    def _get_editable_student(*, student):
        """Retrieve and validate an existing active student."""

        if not isinstance(student, Student) or student.pk is None:
            raise ValidationError(
                "A valid saved student is required."
            )

        try:
            student = (
                Student.objects
                .select_for_update()
                .get(pk=student.pk)
            )
        except Student.DoesNotExist:
            raise ValidationError(
                "The requested student does not exist."
            )

        if student.status != Status.ACTIVE:
            raise ValidationError(
                "Archived students cannot have their guardian "
                "relationships modified."
            )

        return student

    @staticmethod
    @transaction.atomic
    def attach_guardian(*, student, guardian, relationship):
        """Connect an existing guardian to an existing student."""

        student = StudentGuardianService._get_editable_student(
            student=student
        )

        if not isinstance(guardian, Guardian) or guardian.pk is None:
            raise ValidationError(
                "A valid saved guardian is required."
            )

        if not Guardian.objects.filter(pk=guardian.pk).exists():
            raise ValidationError(
                "The requested guardian does not exist."
            )

        if StudentGuardian.objects.filter(
            student=student,
            guardian=guardian,
        ).exists():
            raise ValidationError(
                "This guardian is already connected to this student."
            )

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
    def update_relationship(
        *,
        student,
        guardian_id,
        relationship,
    ):
        """Change the relationship of an existing guardian."""

        student = StudentGuardianService._get_editable_student(
            student=student
        )

        try:
            guardian_id = int(guardian_id)
        except (TypeError, ValueError):
            raise ValidationError("Invalid guardian ID.")

        if guardian_id <= 0:
            raise ValidationError("Invalid guardian ID.")

        try:
            student_guardian = (
                StudentGuardian.objects
                .select_for_update()
                .get(
                    student=student,
                    guardian_id=guardian_id,
                )
            )
        except StudentGuardian.DoesNotExist:
            raise ValidationError(
                "This guardian is not connected to this student."
            )

        student_guardian.relationship = relationship
        student_guardian.full_clean()
        student_guardian.save(update_fields=["relationship"])

        return student_guardian

    @staticmethod
    @transaction.atomic
    def detach_guardian(*, student, guardian_id):
        """Remove a guardian relationship without deleting the guardian."""

        student = StudentGuardianService._get_editable_student(
            student=student
        )

        try:
            guardian_id = int(guardian_id)
        except (TypeError, ValueError):
            raise ValidationError("Invalid guardian ID.")

        if guardian_id <= 0:
            raise ValidationError("Invalid guardian ID.")

        relationships = StudentGuardian.objects.filter(
            student=student
        )

        relationship = relationships.filter(
            guardian_id=guardian_id
        ).first()

        if relationship is None:
            raise ValidationError(
                "This guardian is not connected to this student."
            )

        if relationships.count() <= 1:
            raise ValidationError(
                "A student must have at least one guardian."
            )

        relationship.delete()

        return True

    @staticmethod
    @transaction.atomic
    def sync_guardians(*, student, guardians_data):
        """
        Synchronize all guardian relationships for a student.

        Expected data:
        [
            {
                "guardian_id": 1,
                "relationship": "FATHER",
            },
            {
                "guardian_id": 2,
                "relationship": "MOTHER",
            },
        ]

        Existing guardian records are never deleted.
        """

        student = StudentGuardianService._get_editable_student(
            student=student
        )

        if not isinstance(guardians_data, (list, tuple)):
            raise ValidationError(
                "Guardian data must be provided as a list."
            )

        if not guardians_data:
            raise ValidationError(
                "A student must have at least one guardian."
            )

        # Validate and normalize the submitted data.
        desired_relationships = {}

        for item in guardians_data:
            if not isinstance(item, dict):
                raise ValidationError(
                    "Each guardian entry must be a dictionary."
                )

            guardian_id = item.get("guardian_id")
            relationship = item.get("relationship")

            try:
                guardian_id = int(guardian_id)
            except (TypeError, ValueError):
                raise ValidationError(
                    "Every guardian must have a valid ID."
                )

            if guardian_id <= 0:
                raise ValidationError("Invalid guardian ID.")

            if guardian_id in desired_relationships:
                raise ValidationError(
                    "A guardian cannot be added more than once."
                )

            desired_relationships[guardian_id] = relationship

        # Ensure all submitted guardians exist.
        guardians = Guardian.objects.in_bulk(
            desired_relationships.keys()
        )

        missing_ids = (
            set(desired_relationships.keys()) - set(guardians.keys())
        )

        if missing_ids:
            raise ValidationError(
                "One or more selected guardians do not exist."
            )

        # Lock existing relationships for this student.
        existing_relationships = {
            relation.guardian_id: relation
            for relation in (
                StudentGuardian.objects
                .select_for_update()
                .filter(student=student)
            )
        }

        desired_ids = set(desired_relationships.keys())

        # Remove relationships no longer submitted.
        obsolete_ids = (
            set(existing_relationships.keys()) - desired_ids
        )

        if obsolete_ids:
            StudentGuardian.objects.filter(
                student=student,
                guardian_id__in=obsolete_ids,
            ).delete()

        # Create new relationships or update existing ones.
        for guardian_id, relationship in desired_relationships.items():

            existing = existing_relationships.get(guardian_id)

            if existing:
                existing.relationship = relationship
                existing.full_clean()
                existing.save(update_fields=["relationship"])

            else:
                new_relationship = StudentGuardian(
                    student=student,
                    guardian=guardians[guardian_id],
                    relationship=relationship,
                )

                new_relationship.full_clean()
                new_relationship.save()

        return (
            StudentGuardian.objects
            .filter(student=student)
            .select_related("guardian")
            .order_by("id")
        )

    @staticmethod
    def get_student_guardians(*, student):
        """Retrieve all guardians connected to a student."""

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
