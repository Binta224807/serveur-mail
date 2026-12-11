from django.db import models


class Alias(models.Model):
    """Alias d'adresse : address@domain -> boîte (mailbox) cible.

    Les alias actifs sont synchronisés sur le compte Stalwart de la boîte.
    """

    mailbox = models.ForeignKey(
        "mailboxes.Mailbox", on_delete=models.CASCADE, related_name="aliases"
    )
    address = models.EmailField(help_text="Adresse d'alias complète, ex. info@domain.tld")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("mailbox", "address")
        ordering = ["address"]

    def __str__(self) -> str:
        return f"{self.address} -> {self.mailbox.address}"
