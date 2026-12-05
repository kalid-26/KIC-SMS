from apps.students.choices import (
    GenderChoices,
    GuardianRelationshipChoices,
    AcademicLevelChoices,
    ProgramChoices,
)

from apps.students.models import QuranLevel, Classroom


def student_registration_data(request):
    return {
        "gender_choices": GenderChoices.choices,
        "relationship_choices": GuardianRelationshipChoices.choices,
        "academic_level_choices": AcademicLevelChoices.choices,
        "program_choices": ProgramChoices.choices,

        "quran_levels": QuranLevel.objects.filter(
            is_active=True
        ),

        "classrooms": Classroom.objects.filter(
            is_active=True
        ),
    }