from django.db import models
from django.core.validators import MinValueValidator

class RegistrationSequence(models.Model):
    year = models.PositiveSmallIntegerField(unique=True, validators=[MinValueValidator(1)], help_text="Gregorian year for which the registration sequence is defined.")
    last_number = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)], help_text="The last sequence number used for registrations in this year.")

    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-year']
        verbose_name = "Registration Sequence"
        verbose_name_plural = "Registration Sequences"

    def __str__(self):
        return f"{self.year}: {self.last_number}"