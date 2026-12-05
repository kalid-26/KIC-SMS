from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.students.choices import GenderChoices, ProgramChoices, AcademicLevelChoices

class Status(models.TextChoices):
    ACTIVE = "ACTIVE", "Active"
    ARCHIVED = "ARCHIVED", "Archived"

class Student(models.Model):

    # personal information
    registration_number = models.CharField(max_length=20, unique=True, editable=False)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(blank=True, null=True)
    estimated_age = models.PositiveSmallIntegerField(blank=True, null=True)
    gender = models.CharField(max_length=50, choices=GenderChoices.choices)
    city = models.CharField(max_length=100)
    photo = models.ImageField(upload_to="students/", blank=True, null=True)

    # academic information
    quran_level = models.ForeignKey("students.QuranLevel", on_delete=models.PROTECT, related_name="students")
    classroom = models.ForeignKey("students.Classroom", on_delete=models.PROTECT, related_name="students")
    academic_level = models.CharField(max_length=20, choices=AcademicLevelChoices.choices)
    program = models.CharField(max_length=20, choices=ProgramChoices.choices)

    # guardians relationships
    guardians = models.ManyToManyField(
        "students.Guardian",
        through="students.StudentGuardian",
        related_name="students"
    )

    # registeration and record management
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    archive_reason = models.TextField(blank=True)
    archived_at = models.DateTimeField(blank=True, null=True)

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="registerd_students")
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True, related_name="updated_students")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Student"
        verbose_name_plural = "Students"

    def clean(self):
        super().clean()

        if self.date_of_birth and self.estimated_age is not None:
            raise ValidationError("Provide either date of birth or estimated age not both.")
        
        if not self.date_of_birth and self.estimated_age is None:
            raise ValidationError("Provide date of birth or estimated age.")
        
        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            raise ValidationError("Date of birth cannot be in the future.")
        
    @property
    def age(self):
        if self.date_of_birth:
            today = timezone.localdate()

            return(
                today.year - self.date_of_birth.year 
                - ((today.month, today.day) 
                   < (self.date_of_birth.month, self.date_of_birth.day)
                )
            )

        return self.estimated_age
    def __str__(self):
        return f"{self.registration_number} - {self.first_name} {self.last_name}"
