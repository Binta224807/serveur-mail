import secrets

from django.db import models


def _verification_token() -> str:
    return secrets.token_hex(16)


class Domain(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Actif"
        SUSPENDED = "suspended", "Suspendu"
        PENDING = "pending", "En attente de configuration"

    name = models.CharField(max_length=253, unique=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    # Résultat des dernières vérifications DNS (rempli à la demande)
    dns_status = models.JSONField(default=dict, blank=True)
    dkim_selector = models.CharField(max_length=63, default="stalwart")
    stalwart_id = models.CharField(max_length=64, blank=True, default="")
    stalwart_synced = models.BooleanField(default=False)
    # Domaine principal du service : accueille les boîtes des utilisateurs
    # qui ne possèdent pas de domaine personnel.
    is_service_domain = models.BooleanField(default=False)
    # Vérification de propriété via un enregistrement TXT DNS.
    is_verified = models.BooleanField(default=False)
    verification_token = models.CharField(
        max_length=64, default=_verification_token, editable=False
    )
    # Quota appliqué par défaut aux nouvelles boîtes du domaine (null = aucun).
    default_quota_bytes = models.BigIntegerField(null=True, blank=True)
    # Auto-inscription publique : les visiteurs peuvent créer une boîte
    # sur ce domaine depuis la page d'inscription. Désactivé par défaut.
    allow_self_registration = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name
