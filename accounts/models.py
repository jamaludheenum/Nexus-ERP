from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User Model for NEXUS ERP.
    Uses email as the unique identifier for authentication instead of username.
    """

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin / Owner"
        MANAGER = "MANAGER", "Store Manager"
        CASHIER = "CASHIER", "Cashier / Sales Staff"

    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CASHIER,
        help_text="Designates the staff member's permissions in the ERP."
    )
    phone_number = models.CharField(max_length=15, blank=True)

    # Use email instead of username for login
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"