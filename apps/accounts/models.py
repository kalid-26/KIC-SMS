from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class Role(models.TextChoices):
    ADMIN = "ADMIN", "Admin"
    CO_ADMIN = "CO_ADMIN", "Co-Admin"

class CustomUser(AbstractUser):
    email = models.EmailField(
        unique=True, 
        error_messages={
            "unique": "An account with this email is already exist"
        }
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CO_ADMIN)
    
    def __str__(self):
        return f"{self.get_full_name()} {self.get_role_display()}"
