
from django.db.models import Count, Q

from apps.students.models import Guardian


class GuardianQueryService:
    """
    Handles database queries related to guardian management.

    Responsibilities:
    - Retrieve guardian lists.
    - Apply guardian search filters.
    - Calculate guardian statistics.
    - Retrieve guardian details efficiently.
    """

    @staticmethod
    def get_guardian_list(*, search=""):
        """
        Return guardians with their associated student counts.

        Search supports:
        - First name
        - Middle name
        - Last name
        - Primary phone
        - Secondary phone
        """

        queryset = Guardian.objects.annotate(
            student_count=Count(
                "student_relationships__student",
                distinct=True,
            )
        )

        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search)
                | Q(middle_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(primary_phone__icontains=search)
                | Q(secondary_phone__icontains=search)
            )

        return queryset.order_by(
            "first_name",
            "last_name",
            "pk",
        )

    @staticmethod
    def get_guardian_counts():
        """
        Return overall guardian statistics.

        A connected guardian has at least one student relationship.
        """

        counts = Guardian.objects.aggregate(
            total=Count("id"),
            connected=Count(
                "id",
                filter=Q(
                    student_relationships__isnull=False
                ),
                distinct=True,
            ),
        )

        total = counts["total"]
        connected = counts["connected"]

        return {
            "total": total,
            "connected": connected,
            "unconnected": total - connected,
        }
