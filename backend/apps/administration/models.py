from django.db import models


class PlatformSetting(models.Model):
    """Paramètres généraux de la plateforme (clé/valeur)."""

    key = models.CharField(max_length=64, unique=True)
    value = models.JSONField(default=dict)
    description = models.CharField(max_length=255, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)
