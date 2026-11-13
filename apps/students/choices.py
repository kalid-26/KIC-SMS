from django.db import models

class GenderChoices(models.TextChoices):
    MALE = "MALE", "Male"
    FEMALE = "FEMALE", "Female"

class ProgramChoices(models.TextChoices):
    MORNING = "MORNING", "Morning"
    AFTERNOON = "AFTERNOON", "Afternoon"
    EVENING = "EVENING", "Evening"
    FULL_DAY = "FULL_DAY", "Full Day"

class AcademicLevelChoices(models.TextChoices):
    ELEMENTARY = "ELEMENTARY", "Elementary"
    HIGH_SCHOOL = "HIGH_SCHOOL", "High School"
    PREPARATORY = "PREPARATORY", "Preparatory"
    DIPLOMA = "DIPLOMA", "Diploma"
    DEGREE = "DEGREE", "Degree"
    MASTERS = "MASTERS", "Masters"

class GuardianRelationshipChoices(models.TextChoices):
    FATHER = "FATHER", "Father"
    MOTHER = "MOTHER", "Mother"
    BROTHER = "BROTHER", "Brother"
    SISTER = "SISTER", "Sister"
    LEGAL_GUARDIAN = "LEGAL_GUARDIAN", "Legal Guardian"
    OTHER = "OTHER", "Other"

