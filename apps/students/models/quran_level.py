from django.db import models
from django.core.validators import MinValueValidator

class QuranLevel(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(unique=True, validators=[MinValueValidator(1)])

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order']
        verbose_name = 'Quran Level'
        verbose_name_plural = 'Quran Levels'

    def __str__(self):
        return self.name