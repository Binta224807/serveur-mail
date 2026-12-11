from django.contrib.auth.models import AbstractUser
from django.db import models


class PlatformUser(AbstractUser):
    """Utilisateur de la plateforme d'administration.

    Distinct du compte de messagerie (Mailbox) : un administrateur peut gérer
    la plateforme sans posséder de boîte mail, et inversement.
    """

    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super administrateur"
        ADMIN = "admin", "Administrateur"
        DOMAIN_MANAGER = "domain_manager", "Gestionnaire de domaine"
        USER = "user", "Utilisateur"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.USER)
    is_suspended = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self) -> str:
        return self.email


class DomainAssignment(models.Model):
    """Domaines dont un gestionnaire de domaine est responsable."""

    user = models.ForeignKey(
        PlatformUser, on_delete=models.CASCADE, related_name="domain_assignments"
    )
    domain = models.ForeignKey(
        "domains.Domain", on_delete=models.CASCADE, related_name="managers"
    )

    class Meta:
        unique_together = ("user", "domain")
