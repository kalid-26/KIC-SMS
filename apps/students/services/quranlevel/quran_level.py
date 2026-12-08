
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.students.models import QuranLevel


class QuranLevelService:

    @staticmethod
    @transaction.atomic
    def create_quran_level(*, level_data):

        if not isinstance(level_data, dict):
            raise ValidationError(
                "Quran level data must be provided as a dictionary."
            )

        level = QuranLevel(**level_data)

        level.full_clean()
        level.save()

        return level

    @staticmethod
    @transaction.atomic
    def update_quran_level(*, level, level_data):

        if not isinstance(level, QuranLevel) or level.pk is None:
            raise ValidationError(
                "A valid saved Quran level is required."
            )

        allowed_fields = {
            "name",
            "description",
            "order",
            "is_active",
        }

        for field, value in level_data.items():

            if field not in allowed_fields:
                raise ValidationError(
                    f"Updating '{field}' is not allowed."
                )

            setattr(level, field, value)

        level.full_clean()
        level.save()

        return level

    @staticmethod
    @transaction.atomic
    def deactivate_quran_level(*, level):

        if not isinstance(level, QuranLevel) or level.pk is None:
            raise ValidationError(
                "A valid saved Quran level is required."
            )

        if not level.is_active:
            return level

        level.is_active = False

        level.save(update_fields=[
            "is_active",
            "updated_at",
        ])

        return level

    @staticmethod
    @transaction.atomic
    def activate_quran_level(*, level):

        if not isinstance(level, QuranLevel) or level.pk is None:
            raise ValidationError(
                "A valid saved Quran level is required."
            )

        if level.is_active:
            return level

        level.is_active = True

        level.save(update_fields=[
            "is_active",
            "updated_at",
        ])

        return level
