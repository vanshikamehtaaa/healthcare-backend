"""Doctor model for healthcare provider records."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from core.validators import phone_validator


class Doctor(models.Model):
    """Stores doctor profiles accessible to authenticated users."""

    name = models.CharField(max_length=150)
    specialization = models.CharField(max_length=150, db_index=True)
    email = models.EmailField(unique=True, max_length=255)
    phone = models.CharField(max_length=20, validators=[phone_validator])
    experience_years = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(80)],
    )
    hospital = models.CharField(max_length=200, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doctors_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "doctors"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"

