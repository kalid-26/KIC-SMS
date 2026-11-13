from django.db import models
from apps.students.choices import GuardianRelationshipChoices


class StudentGuardian(models.Model):
    student = models.ForeignKey("students.Student", on_delete=models.CASCADE, related_name="guardian_relationships")
    guardian = models.ForeignKey("students.Guardian", on_delete=models.PROTECT, related_name="student_relationships")
    relationship = models.CharField(max_length=30, choices=GuardianRelationshipChoices.choices)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "guardian"],
                name="unique_student_guardian"
            ),
        ]

    def __str__(self):
        return (
            f"{self.guardian} - "
            f"{self.get_relationship_display()} "
            f"of {self.student}"
        )