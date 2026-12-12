"""Crée les données de test locales : domaine + comptes alice/bob/admin.

Usage :
    python manage.py seed_test_data [--password MOTDEPASSE]
"""

from django.core.management.base import BaseCommand

from apps.domains.models import Domain
from apps.mailboxes.models import Mailbox
from apps.stalwart.tasks import sync_domain, sync_mailbox


class Command(BaseCommand):
    help = "Crée le domaine et les boîtes de test locaux (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--domain", default="example.test")
        parser.add_argument("--password", default="Test1234!local")

    def handle(self, *args, **options):
        domain, created = Domain.objects.get_or_create(
            name=options["domain"],
            defaults={
                "status": Domain.Status.ACTIVE,
                # Domaine principal du service en environnement de test :
                # accueille les boîtes des utilisateurs sans domaine propre.
                "is_service_domain": True,
                "is_verified": True,
            },
        )
        if domain.status != Domain.Status.ACTIVE:
            domain.status = Domain.Status.ACTIVE
            domain.save(update_fields=["status"])
        if not domain.is_service_domain:
            domain.is_service_domain = True
            domain.save(update_fields=["is_service_domain"])
        self.stdout.write(("créé" if created else "existant") + f" : {domain.name}")
        sync_domain.delay(domain.id)

        for local_part in ("alice", "bob", "admin"):
            mailbox, created = Mailbox.objects.get_or_create(
                domain=domain,
                local_part=local_part,
                defaults={
                    "status": Mailbox.Status.ACTIVE,
                    "initial_password": options["password"],
                },
            )
            if created or not mailbox.stalwart_synced:
                if not created and not mailbox.initial_password:
                    mailbox.initial_password = options["password"]
                    mailbox.save(update_fields=["initial_password"])
                sync_mailbox.delay(mailbox.id)
                self.stdout.write(f"  + {mailbox.address} (synchro demandée, mdp : {options['password']})")
            else:
                self.stdout.write(f"  = {mailbox.address} (synchronisé)")

        self.stdout.write(self.style.SUCCESS("Seed terminé."))
