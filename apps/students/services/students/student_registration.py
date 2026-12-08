from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
 
from apps.students.models import Student, Guardian, Classroom, QuranLevel
from apps.students.models.student import Status
from apps.students.services.students.registration_service import RegistrationService
from apps.students.services.guardians.guardian_service import GuardianService
from apps.students.services.students.student_guardian_service import StudentGuardianService

class StudentRegistrationService:
    
    @staticmethod
    @transaction.atomic
    def create_student(*, student_data, guardians_data, created_by):
        # validating the staff
        if not created_by or created_by.pk is None:
            raise ValidationError("A valid staff user is required to register")
        
        #validating student data
        if not isinstance(student_data, dict):
            raise ValidationError("Student data must be provided as a dictionary")

        student_data = student_data.copy()
        # Validate classroom assignment.
        classroom = student_data.get("classroom")

        if not isinstance(classroom, Classroom) or classroom.pk is None:
            raise ValidationError("A valid classroom must be selected.")

        try:
            classroom = Classroom.objects.get(pk=classroom.pk)
        except Classroom.DoesNotExist:
            raise ValidationError("The selected classroom does not exist.")

        if not classroom.is_active:
            raise ValidationError(
                "You cannot register a student in an inactive classroom."
            )

        # Use the latest classroom instance from the database.
        student_data["classroom"] = classroom
        quran_level = student_data.get("quran_level")

        if not isinstance(quran_level, QuranLevel) or quran_level.pk is None:
            raise ValidationError("A valid Quran level must be selected.")

        try:
            quran_level = QuranLevel.objects.get(pk=quran_level.pk)
        except QuranLevel.DoesNotExist:
            raise ValidationError("The selected Quran level does not exist.")

        if not quran_level.is_active:
            raise ValidationError(
                "You cannot register a student in an inactive Quran level."
            )

        student_data["quran_level"] = quran_level
        if "registration_number" in student_data:
            raise ValidationError("Registration numbers are generated automatically")

        # validating guardian data
        if not isinstance(guardians_data, (list, tuple)):
            raise ValidationError("Guardians data must be provided as a list")

        if not guardians_data:
            raise ValidationError("A student must be at least one guardian")

        # generate registration number
        registration_number = (
            RegistrationService.generate_registration_number()
        )

        # create a student 
        student = Student(
            **student_data,
            registration_number=registration_number,
            created_by=created_by
        )

        student.full_clean()
        student.save()

       
        # Process every guardian
        for guardian_item in guardians_data:

            if not isinstance(guardian_item, dict):
                raise ValidationError(
                    "Each guardian entry must be a dictionary."
                )

            guardian_id = guardian_item.get("guardian_id")
            guardian_data = guardian_item.get("guardian_data")
            relationship = guardian_item.get("relationship")

            # Exactly one guardian source must be provided.
            if (guardian_id is None) == (guardian_data is None):
                raise ValidationError(
                    "Provide either guardian_id or guardian_data, not both."
                )

            if not relationship:
                raise ValidationError(
                    "Guardian relationship is required."
                )

            # Option A: Retrieve an existing guardian.
            if guardian_id is not None:

                guardian = Guardian.objects.filter(
                    pk=guardian_id
                ).first()

                if guardian is None:
                    raise ValidationError(
                        f"Guardian with ID {guardian_id} does not exist."
                    )

            # Option B: Create a new independent guardian.
            else:

                if not isinstance(guardian_data, dict):
                    raise ValidationError(
                        "New guardian data must be a dictionary."
                    )

                guardian = GuardianService.create_guardian(
                    **guardian_data
                )

            # Connect the resolved guardian to the student.
            StudentGuardianService.attach_guardian(
                student=student,
                guardian=guardian,
                relationship=relationship,
            )
 

        return student

    @staticmethod
    def find_existing_students(*, registration_number, first_name, middle_name, last_name, guardian_phone):
        if registration_number:
            return Student.objects.filter(
                registration_number__iexact=registration_number.strip()
            ).select_related(
                "classroom",
                "quran_level",
            ).prefetch_related(
                "guardians",
            )
        
        # building possible match conditions
        query = Q()
        name_conditions = Q()

        if first_name and first_name.strip():
            name_conditions &= Q(
                first_name__iexact=first_name.strip()
            )

        if middle_name and middle_name.strip():
            name_conditions &= Q(
                middle_name__iexact=middle_name.strip()
            )

        if last_name and last_name.strip():
            name_conditions &= Q(
                last_name__iexact=last_name.strip()
            )

        # adding name conditions when at least one name is provided 

        if name_conditions:
            query |= name_conditions

        # search using guardians phone numbers
        if guardian_phone and guardian_phone.strip():
            phone = guardian_phone.strip()

            query |= (
                Q(guardians__primary_phone__iexact=phone)
                | Q(guardians__secondary_phone__iexact=phone)
            )

        # require at least one search criterion
        if not query:
            raise ValidationError("" \
            "Provide a registration number, student name, "
            "or guardian phone number"
        )

        return Student.objects.filter(query).distinct().select_related(
            "classroom", "quran_level",
            ).prefetch_related("guardians")

    
    @staticmethod
    @transaction.atomic
    def reactivate_student(*, student, updated_by):

        # Validate the staff user.
        if updated_by is None or updated_by.pk is None:
            raise ValidationError(
                "A valid staff user is required to reactivate a student."
            )

        # Validate the student instance.
        if not isinstance(student, Student) or student.pk is None:
            raise ValidationError(
                "A valid saved student record is required."
            )

        # Retrieve the latest database record.
        try:
            student = Student.objects.get(pk=student.pk)
        except Student.DoesNotExist:
            raise ValidationError(
                "The requested student does not exist."
            )

        # Prevent reactivating an already active student.
        if student.status == Status.ACTIVE:
            raise ValidationError(
                "The student is already active."
            )

        # Reactivate the student.
        student.status = Status.ACTIVE
        student.archive_reason = ""
        student.archived_at = None
        student.updated_by = updated_by

        # Validate and save.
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
