
from django.db.models import Count, Q, Prefetch
from apps.students.models import Student, StudentGuardian

from apps.students.models import Student
from apps.students.models.student import Status
from apps.students.choices import ProgramChoices


class StudentQueryService:

    @staticmethod
    def get_student_list(
        *,
        search="",
        quran_level="",
        classroom="",
        program="",
        status="",
    ):
        queryset = (
            Student.objects
            .select_related("quran_level", "classroom")
            .order_by("-created_at")
        )

        # Search by registration number or any part of the student's name.
        if search:
            search_terms = search.strip().split()

            for term in search_terms:
                queryset = queryset.filter(
                    Q(registration_number__icontains=term)
                    | Q(first_name__icontains=term)
                    | Q(middle_name__icontains=term)
                    | Q(last_name__icontains=term)
                )

        # Filter by Quran level.
        if quran_level:
            if quran_level.isdigit():
                queryset = queryset.filter(quran_level_id=int(quran_level))
            else:
                queryset = queryset.none()

        # Filter by classroom.
        if classroom:
            if classroom.isdigit():
                queryset = queryset.filter(classroom_id=int(classroom))
            else:
                queryset = queryset.none()

        # Filter by program.
        if program:
            valid_programs = dict(ProgramChoices.choices)

            if program in valid_programs:
                queryset = queryset.filter(program=program)
            else:
                queryset = queryset.none()

        # Filter by student status.
        if status:
            valid_statuses = dict(Status.choices)

            if status in valid_statuses:
                queryset = queryset.filter(status=status)
            else:
                queryset = queryset.none()

        return queryset

    @staticmethod
    def get_student_counts():
        return Student.objects.aggregate(
            total=Count("pk"),
            active=Count("pk", filter=Q(status=Status.ACTIVE)),
            archived=Count("pk", filter=Q(status=Status.ARCHIVED)),
        )



    @staticmethod
    def get_student_detail_queryset():
        """
        Optimized queryset for the student profile page.
        Includes academic information, staff records and guardians.
        """
        guardian_relationships = (
            StudentGuardian.objects
            .select_related("guardian")
            .order_by("id")
        )

        return (
            Student.objects
            .select_related(
                "quran_level",
                "classroom",
                "created_by",
                "updated_by",
            )
            .prefetch_related(
                Prefetch(
                    "guardian_relationships",
                    queryset=guardian_relationships,
                )
            )
        )