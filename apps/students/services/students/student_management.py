from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.db.models import Q

from apps.students.models import Student
from apps.students.models.student import Status

class StudentService:

    @staticmethod
    def search_students(*, search=None, status=None, classroom_id=None, quran_level_id=None):

        queryset = Student.objects.all()

        # Search by student information or guardian phone
        if search is not None:
            if not isinstance(search, str):
                raise ValidationError("Search value must be a text")

            search = search.strip()

            if search:
                queryset = queryset.filter(
                    Q(registration_number__icontains=search)
                    | Q(first_name__icontains=search)
                    | Q(middle_name__icontains=search)
                    | Q(last_name__icontains=search)
                    | Q(guardians__primary_phone__icontains=search)
                    | Q(guardians__secondary_phone__icontains=search)
                ).distinct()

        # Filter by student status
        if status is not None:
            if status not in Status.values:
                raise ValidationError("Invalid student status")

            queryset = queryset.filter(status=status)

        # Filter by classroom
        if classroom_id is not None:
            queryset = queryset.filter(classroom_id=classroom_id)

        # Filter by Quran level
        if quran_level_id is not None:
            queryset = queryset.filter(quran_level_id=quran_level_id)

        # Optimize related object retrieval
        return (
            queryset
            .select_related("classroom", "quran_level")
            .prefetch_related("guardians")
            .order_by("-created_at")
        )

    

    @staticmethod
    def get_student_details(*, student_id=None, registration_number=None):

        # Exactly one lookup method must be provided
        if (student_id is None) == (registration_number is None):
            raise ValidationError(
                "Provide either a student ID or registration number"
            )

        queryset = (
            Student.objects
            .select_related("classroom", "quran_level")
            .prefetch_related(
                "guardian_relationships__guardian"
            )
        )

        if student_id is not None:
            if (
                isinstance(student_id, bool)
                or not isinstance(student_id, int)
                or student_id <= 0
            ):
                raise ValidationError("Invalid student ID")

            return queryset.get(pk=student_id)

        if not isinstance(registration_number, str):
            raise ValidationError("Registration number must be text")

        registration_number = registration_number.strip()

        if not registration_number:
            raise ValidationError(
                "Registration number cannot be empty"
            )

        return queryset.get(
            registration_number=registration_number
        )


    @staticmethod
    def update_student(*, student_id, updated_by, update_data):
        if (
            isinstance(student_id, bool)
            or not isinstance(student_id, int)
            or student_id <= 0
        ):
            raise ValidationError("Invalid student ID")

        if not isinstance(update_data, dict) or not update_data:
            raise ValidationError("Provide valid student information to update")

        if updated_by is None or updated_by.pk is None:
            raise ValidationError("A valid user is required to update a student")

        allowed_fields = {
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "date_of_birth",
            "estimated_age",
            "city",
            "photo",
            "quran_level",
            "academic_level",
            "program",
            "classroom",
        }

        invalid_fields = set(update_data) - allowed_fields

        if invalid_fields:
            raise ValidationError(
                f"These fields cannot be updated: "
                f"{', '.join(sorted(invalid_fields))}"
            )
         
        with transaction.atomic():
            student = Student.objects.get(pk=student_id)

            if student.status != Status.ACTIVE:
                raise ValidationError(
                    "Archived students cannot be updated"
                )
            for field, value in update_data.items():
                setattr(student, field, value)

            student.updated_by = updated_by

            student.full_clean()
            student.save() 

            return student
        
    @staticmethod
    def archive_student(*, student_id, reason, archived_by):

        if (
            isinstance(student_id, bool)
            or not isinstance(student_id, int)
            or student_id <= 0
        ):
            raise ValidationError("Invalid student ID")

        if not isinstance(reason, str) or not reason.strip():
            raise ValidationError("An archive reason is required")

        if archived_by is None or archived_by.pk is None:
            raise ValidationError("A valid user is required to archive a student")

        student = Student.objects.get(pk=student_id)

        if student.status == Status.ARCHIVED:
            raise ValidationError("This student already archived")
        
        student.status = Status.ARCHIVED
        student.archive_reason = reason.strip()
        student.archived_at = timezone.now()
        student.updated_by = archived_by

        student.full_clean()
        student.save(
            update_fields=[
                "status",
                "archive_reason",
                "archived_at",
                "updated_by",
                "updated_at"
            ]
        )

        return student


    @staticmethod
    @transaction.atomic
    def reactivate_student(*, student_id, reactivated_by):
        """
        Reactivate an archived student.
        """

        # 1. Validate student ID
        if (
            isinstance(student_id, bool)
            or not isinstance(student_id, int)
            or student_id <= 0
        ):
            raise ValidationError("Invalid student ID")

        # 2. Validate the user performing the action
        if reactivated_by is None or reactivated_by.pk is None:
            raise ValidationError(
                "A valid user is required to reactivate a student"
            )

        # 3. Retrieve and lock the student
        try:
            student = Student.objects.select_for_update().get(
                pk=student_id
            )
        except Student.DoesNotExist:
            raise ValidationError("Student not found")

        # 4. Ensure the student is archived
        if student.status != Status.ARCHIVED:
            raise ValidationError(
                "Only archived students can be reactivated"
            )

        # 5. Restore the student
        student.status = Status.ACTIVE
        student.archive_reason = ""
        student.archived_at = None
        student.updated_by = reactivated_by

        # 6. Validate and save
        student.full_clean()

        student.save(
            update_fields=[
                "status",
                "archive_reason",
                "archived_at",
                "updated_by",
                "updated_at",
            ]
        )

        return student