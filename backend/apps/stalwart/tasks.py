"""Tâches Celery de synchronisation PostgreSQL -> Stalwart.

Les opérations sont conçues pour être idempotentes : relancer une tâche
après un échec ne crée pas de doublon côté Stalwart.

Verrou anti-doublon : chaque tâche de synchro acquiert un verrou Redis
(``cache.add``) à son démarrage — deux exécutions concurrentes de la même
entité ne peuvent pas se chevaucher, et une tâche déjà en cours n'est pas
relancée par le balayage périodique.
"""

import logging
import re
import time

from celery import shared_task
from django.core.cache import cache

from .client import StalwartClient, StalwartError

logger = logging.getLogger(__name__)

# Durée de vie d'un verrou de synchro : borne un verrou oublié si le worker
# meurt en plein milieu d'une tâche. Doit rester > temps d'une synchro.
SYNC_LOCK_TTL = 600


def _lock_acquire(key: str) -> bool:
    """Tente d'acquérir le verrou de synchro. False si déjà détenu."""
    return cache.add(key, 1, timeout=SYNC_LOCK_TTL)


def _lock_release(key: str) -> None:
    cache.delete(key)


def _lock_held(key: str) -> bool:
    return cache.get(key) is not None


def mailbox_lock_key(mailbox_pk: int) -> str:
    return f"stalwart-sync:mailbox:{mailbox_pk}"


@shared_task(bind=True, max_retries=5, retry_backoff=True)
def sync_domain(self, domain_pk: int) -> None:
    """Crée/met à jour le domaine sur Stalwart."""
    from apps.domains.models import Domain

    try:
        domain = Domain.objects.get(pk=domain_pk)
    except Domain.DoesNotExist:
        logger.info("sync_domain(%s) : domaine supprimé, abandon", domain_pk)
        return
    lock_key = f"stalwart-sync:domain:{domain_pk}"
    if not _lock_acquire(lock_key):
        logger.info("sync_domain(%s) : déjà en cours, abandon", domain_pk)
        return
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
    finally:
        _lock_release(lock_key)


@shared_task(bind=True, max_retries=5, retry_backoff=True)
def sync_mailbox(self, mailbox_pk: int) -> None:
    """Crée/met à jour le compte Stalwart de la boîte mail."""
    from apps.mailboxes.models import Mailbox

    try:
        mailbox = Mailbox.objects.select_related("domain").get(pk=mailbox_pk)
    except Mailbox.DoesNotExist:
        # Boîte supprimée entre l'enqueue et l'exécution : rien à faire,
        # ne pas faire échouer le worker pour un objet disparu.
        logger.info("sync_mailbox(%s) : boîte supprimée, abandon", mailbox_pk)
        return

    lock_key = mailbox_lock_key(mailbox_pk)
    if not _lock_acquire(lock_key):
        logger.info("sync_mailbox(%s) : déjà en cours, abandon", mailbox_pk)
        return
    try:
        client = StalwartClient()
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
    finally:
        _lock_release(lock_key)


@shared_task
def requeue_unsynced_mailboxes() -> int:
    """Filet de sécurité périodique : remet en file les boîtes dont la
    synchro n'a jamais abouti (tâche perdue, worker down, retries épuisés).

    Bornes anti-boucle :
    - on saute les boîtes suspendues ;
    - on saute les boîtes modifiées récemment (une synchro est probablement
      déjà en file ou en cours) ;
    - on saute les boîtes dont le verrou de synchro est détenu.
    """
    from datetime import timedelta

    from django.utils import timezone

    from apps.mailboxes.models import Mailbox

    stale_before = timezone.now() - timedelta(seconds=120)
    ids = (
        Mailbox.objects.filter(stalwart_synced=False)
        .exclude(status=Mailbox.Status.SUSPENDED)
        .filter(updated_at__lt=stale_before)
        .values_list("id", flat=True)
    )
    queued = 0
    for pk in ids:
        if _lock_held(mailbox_lock_key(pk)):
            continue
        sync_mailbox.delay(pk)
        queued += 1
    if queued:
        logger.info(
            "requeue_unsynced_mailboxes : %d boîte(s) remise(s) en file", queued
        )
    return queued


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

    try:
        mailbox = Mailbox.objects.prefetch_related("aliases").get(pk=mailbox_pk)
    except Mailbox.DoesNotExist:
        logger.info("sync_aliases(%s) : boîte supprimée, abandon", mailbox_pk)
        return
    if not mailbox.stalwart_account_id:
        return
    lock_key = f"stalwart-sync:aliases:{mailbox_pk}"
    if not _lock_acquire(lock_key):
        logger.info("sync_aliases(%s) : déjà en cours, abandon", mailbox_pk)
        return
    addresses = [a.address for a in mailbox.aliases.all() if a.is_active]
    try:
        StalwartClient().set_account_aliases(
            mailbox.stalwart_account_id, addresses
        )
    except StalwartError as exc:
        raise self.retry(exc=exc) from exc
    finally:
        _lock_release(lock_key)
