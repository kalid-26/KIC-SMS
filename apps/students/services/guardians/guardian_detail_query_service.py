
from django.db.models import Prefetch

from apps.students.models import Guardian, StudentGuardian


class GuardianDetailQueryService:
    """
    Handles database queries required for guardian detail pages.
    """

    @staticmethod
    def get_guardian_detail(*, guardian_id):
        """
        Retrieve a guardian with all associated student relationships.

        Returns:
            Guardian instance if found, otherwise None.
        """

        student_relationships = (
            StudentGuardian.objects
            .select_related("student")
            .order_by(
                "student__first_name",
                "student__last_name",
                "pk",
            )
        )

        return (
            Guardian.objects
            .prefetch_related(
                Prefetch(
                    "student_relationships",
                    queryset=student_relationships,
                    to_attr="prefetched_student_relationships",
                )
            )
            .filter(pk=guardian_id)
            .first()
        )
