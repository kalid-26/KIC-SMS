from django.db import transaction
from django.utils import timezone

from apps.students.models.registration import RegistrationSequence

class RegistrationService:
    @staticmethod

    def generate_registration_number():
        year = timezone.localdate().year

        with transaction.atomic():
            sequence, created = (
                RegistrationSequence.objects
                .select_for_update()
                .get_or_create(
                    year=year,
                    defaults={"last_number": 0}
                )
            )
            sequence.last_number += 1
            sequence.save(update_fields=["last_number", "updated_at"])

            registration_number = (
                f"KIC-{sequence.last_number:04d}-{year}"
            )

            return registration_number