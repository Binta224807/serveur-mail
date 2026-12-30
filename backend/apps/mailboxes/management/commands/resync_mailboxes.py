"""Remet en file la synchronisation Stalwart des boîtes non synchronisées.

Usage : python manage.py resync_mailboxes [--all]
  --all : inclut aussi les boîtes suspendues.
"""

from django.core.management.base import BaseCommand

from apps.mailboxes.models import Mailbox
from apps.stalwart.tasks import sync_mailbox


class Command(BaseCommand):
    help = "Relance sync_mailbox pour toutes les boîtes non synchronisées."

    def add_arguments(self, parser):
        parser.add_argument(
            "--all",
            action="store_true",
            help="Inclure les boîtes suspendues.",
        )

    def handle(self, *args, **options):
        qs = Mailbox.objects.filter(stalwart_synced=False)
        if not options["all"]:
            qs = qs.exclude(status=Mailbox.Status.SUSPENDED)
        count = 0
        for mailbox in qs:
            sync_mailbox.delay(mailbox.id)
            count += 1
            self.stdout.write(f"  → {mailbox.address} (pk={mailbox.id})")
        self.stdout.write(self.style.SUCCESS(f"{count} boîte(s) remise(s) en file."))
