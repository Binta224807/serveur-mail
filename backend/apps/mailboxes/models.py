from django.db import models


class Mailbox(models.Model):
    """Boîte mail : référence locale synchronisée avec un compte Stalwart."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Actif"
        SUSPENDED = "suspended", "Suspendu"
        PENDING = "pending", "En cours de création"

    domain = models.ForeignKey(
        "domains.Domain", on_delete=models.CASCADE, related_name="mailboxes"
    )
    local_part = models.CharField(max_length=64)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    quota_bytes = models.BigIntegerField(
        null=True, blank=True, help_text="Quota disque en octets (null = défaut)"
    )
    display_name = models.CharField(max_length=120, blank=True, default="")
    # Mot de passe initial, gardé en mémoire le temps de la synchro puis vidé
    initial_password = models.CharField(max_length=128, blank=True, default="")
    stalwart_account_id = models.CharField(max_length=64, blank=True, default="")
    stalwart_synced = models.BooleanField(default=False)
    # Dernier échec de synchro Stalwart, visible dans l'admin
    sync_error = models.TextField(blank=True, default="")
    owner = models.ForeignKey(
        "users.PlatformUser",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="mailboxes",
        help_text="Utilisateur de la plateforme propriétaire de la boîte",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("domain", "local_part")
        ordering = ["local_part"]

    @property
    def address(self) -> str:
        return f"{self.local_part}@{self.domain.name}"

    def __str__(self) -> str:
        return self.address
