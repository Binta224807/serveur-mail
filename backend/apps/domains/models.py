from django.db import models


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
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name
