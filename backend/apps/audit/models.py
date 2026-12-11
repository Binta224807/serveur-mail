from django.db import models


class AuditLog(models.Model):
    """Journal des opérations d'administration de la plateforme."""

    actor = models.ForeignKey(
        "users.PlatformUser", null=True, on_delete=models.SET_NULL
    )
    action = models.CharField(max_length=64)
    target = models.CharField(max_length=255, blank=True, default="")
    detail = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
