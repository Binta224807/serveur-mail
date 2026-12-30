"""Tâches Celery de synchronisation PostgreSQL -> Stalwart.

Les opérations sont conçues pour être idempotentes : relancer une tâche
après un échec ne crée pas de doublon côté Stalwart.
"""

import logging
import re

from celery import shared_task

from .client import StalwartClient, StalwartError

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=5, retry_backoff=True)
def sync_domain(self, domain_pk: int) -> None:
    """Crée/met à jour le domaine sur Stalwart."""
    from apps.domains.models import Domain

    domain = Domain.objects.get(pk=domain_pk)
    client = StalwartClient()
    try:
        domain.stalwart_id = client.ensure_domain(domain.name)
        client.set_domain_enabled(
            domain.stalwart_id, domain.status == Domain.Status.ACTIVE
        )
    except StalwartError as exc:
        logger.warning("sync_domain(%s) échoué : %s", domain.name, exc)
        raise self.retry(exc=exc) from exc
    else:
        domain.stalwart_synced = True
        domain.save(update_fields=["stalwart_id", "stalwart_synced", "updated_at"])


@shared_task(bind=True, max_retries=5, retry_backoff=True)
def sync_mailbox(self, mailbox_pk: int) -> None:
    """Crée le compte Stalwart correspondant à la boîte mail."""
    from apps.mailboxes.models import Mailbox

    mailbox = Mailbox.objects.select_related("domain").get(pk=mailbox_pk)
    client = StalwartClient()
    try:
        domain_id = client.ensure_domain(mailbox.domain.name)
        account_id = client.query_account(mailbox.local_part, domain_id)
        if not account_id:
            if not mailbox.initial_password:
                raise StalwartError("Mot de passe initial absent, création impossible.")
            account_id = client.create_account(
                mailbox.local_part,
                domain_id,
                mailbox.initial_password,
                quota_bytes=mailbox.quota_bytes or None,
            )
        # Le compte existe (créé à l'instant ou déjà présent) : appliquer le
        # mot de passe en attente (ex. reset_password sur une boîte non synchro)
        # puis le vider pour ne pas rejouer la rotation à chaque resync.
        if mailbox.initial_password:
            client.set_account_password(account_id, mailbox.initial_password)
            mailbox.initial_password = ""
        if mailbox.quota_bytes:
            client.set_account_quota(account_id, mailbox.quota_bytes)
    except StalwartError as exc:
        logger.warning("sync_mailbox(%s) échoué : %s", mailbox.address, exc)
        # Extraire la description lisible de l'erreur JMAP si présente
        m = re.search(r"description['\"]:\s*['\"]([^'\"]+)", str(exc))
        mailbox.sync_error = m.group(1) if m else str(exc)
        mailbox.save(update_fields=["sync_error", "updated_at"])
        raise self.retry(exc=exc) from exc
    else:
        mailbox.stalwart_account_id = account_id
        mailbox.stalwart_synced = True
        mailbox.sync_error = ""
        if mailbox.status == Mailbox.Status.PENDING:
            mailbox.status = Mailbox.Status.ACTIVE
        mailbox.save(
            update_fields=[
                "stalwart_account_id",
                "stalwart_synced",
                "sync_error",
                "initial_password",
                "status",
                "updated_at",
            ]
        )


@shared_task
def requeue_unsynced_mailboxes() -> int:
    """Filet de sécurité périodique : remet en file les boîtes jamais
    synchronisées (tâche perdue, worker down, retries épuisés…)."""
    from datetime import timedelta

    from django.utils import timezone

    from apps.mailboxes.models import Mailbox

    stale_before = timezone.now() - timedelta(minutes=10)
    ids = (
        Mailbox.objects.filter(stalwart_synced=False)
        .exclude(status=Mailbox.Status.SUSPENDED)
        .filter(updated_at__lt=stale_before)
        .values_list("id", flat=True)
    )
    for pk in ids:
        sync_mailbox.delay(pk)
    if ids:
        logger.info("requeue_unsynced_mailboxes : %d boîte(s) remise(s) en file", len(ids))
    return len(ids)


@shared_task(bind=True, max_retries=5, retry_backoff=True)
def delete_stalwart_account(self, account_id: str) -> None:
    """Supprime un compte côté Stalwart (après suppression locale)."""
    try:
        StalwartClient().delete_account(account_id)
    except StalwartError as exc:
        logger.warning("delete_stalwart_account(%s) échoué : %s", account_id, exc)
        raise self.retry(exc=exc) from exc


@shared_task(bind=True, max_retries=5, retry_backoff=True)
def sync_aliases(self, mailbox_pk: int) -> None:
    """Pousse la liste des alias de la boîte vers Stalwart."""
    from apps.mailboxes.models import Mailbox

    mailbox = Mailbox.objects.prefetch_related("aliases").get(pk=mailbox_pk)
    if not mailbox.stalwart_account_id:
        return
    addresses = [a.address for a in mailbox.aliases.all() if a.is_active]
    try:
        StalwartClient().set_account_aliases(
            mailbox.stalwart_account_id, addresses
        )
    except StalwartError as exc:
        raise self.retry(exc=exc) from exc
