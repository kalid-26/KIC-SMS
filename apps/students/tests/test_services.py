from django.test import TestCase
from unittest.mock import patch

from apps.students.services.registration_service import RegistrationService
from apps.students.services.registration_service import RegistrationSequence

class RegistrationServiceTest(TestCase):
    def test_generate_first_registration_number(self):
        registration_number = RegistrationService.generate_registration_number()

        self.assertEqual(registration_number, f"KIC-0001-{RegistrationSequence.objects.first().year}")

    
    def test_generates_sequential_registration_numbers(self):
        first_number = (
            RegistrationService.generate_registration_number()
        )

        second_number = (
            RegistrationService.generate_registration_number()
        )

        year = RegistrationSequence.objects.first().year

        self.assertEqual(first_number, f"KIC-0001-{year}")
        self.assertEqual(second_number, f"KIC-0002-{year}")


    
    @patch("apps.students.services.registration_service.timezone.localdate")
    def test_starts_new_sequence_for_new_year(self, mock_localdate):

        # Generate registration numbers for 2026
        mock_localdate.return_value.year = 2026

        first_2026 = (
            RegistrationService.generate_registration_number()
        )

        # Change simulated year to 2027
        mock_localdate.return_value.year = 2027

        first_2027 = (
            RegistrationService.generate_registration_number()
        )

        # Verify generated numbers
        self.assertEqual(first_2026, "KIC-0001-2026")
        self.assertEqual(first_2027, "KIC-0001-2027")

        # Verify both yearly sequences exist independently
        self.assertEqual(
            RegistrationSequence.objects.count(), 2
        )

