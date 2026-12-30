"""Tests du mécanisme de synchronisation PostgreSQL -> Stalwart.

Couvre : création de boîte, succès/échec de synchro, indisponibilité
Stalwart, boîtes supprimées, verrous anti-doublon, balayage périodique,
reset de mot de passe sur boîte non synchronisée et idempotence.
"""

from datetime import timedelta
from unittest.mock import MagicMock, patch

import pytest
from django.core.cache import cache
from django.utils import timezone

from apps.mailboxes.models import Mailbox
from apps.stalwart import tasks
from apps.stalwart.client import StalwartError


@pytest.fixture(autouse=True)
def _clear_sync_locks():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def mailbox(db, domain):
    """Écrase la fixture conftest : une boîte synchronisable a besoin
    d'un mot de passe initial pour la création du compte Stalwart."""
    return Mailbox.objects.create(
        domain=domain,
        local_part="alice",
        status=Mailbox.Status.ACTIVE,
        initial_password="InitPass123!",
    )


def mock_client() -> MagicMock:
    client = MagicMock()
    client.ensure_domain.return_value = "dom1"
    client.query_account.return_value = None
    client.create_account.return_value = "acc1"
    return client


class TestSyncMailbox:
    def test_success_creates_account_and_marks_synced(self, mailbox):
        client = mock_client()
        with patch("apps.stalwart.tasks.StalwartClient", return_value=client):
            tasks.sync_mailbox.apply(args=[mailbox.id])

        mailbox.refresh_from_db()
        assert mailbox.stalwart_synced is True
        assert mailbox.stalwart_account_id == "acc1"
        assert mailbox.sync_error == ""
        assert mailbox.status == Mailbox.Status.ACTIVE
        client.create_account.assert_called_once()

    def test_deleted_mailbox_does_not_fail(self, db):
        """Une tâche en file pour une boîte supprimée doit abandonner
        proprement sans erreur ni retry."""
        with patch("apps.stalwart.tasks.StalwartClient") as cls:
            tasks.sync_mailbox.apply(args=[999999])
        cls.assert_not_called()

    def test_lock_prevents_concurrent_run(self, mailbox):
        """Si une synchro est déjà en cours (verrou détenu), la tâche
        abandonne sans appeler Stalwart."""
        cache.add(tasks.mailbox_lock_key(mailbox.id), 1, timeout=600)
        with patch("apps.stalwart.tasks.StalwartClient") as cls:
            tasks.sync_mailbox.apply(args=[mailbox.id])
        cls.assert_not_called()

    def test_stalwart_error_sets_sync_error_and_retries(self, mailbox):
        client = mock_client()
        client.ensure_domain.side_effect = StalwartError(
            "x:Domain/set -> forbidden: no rights"
        )
        with patch("apps.stalwart.tasks.StalwartClient", return_value=client):
            result = tasks.sync_mailbox.apply(args=[mailbox.id])

        assert result.failed()

        mailbox.refresh_from_db()
        assert mailbox.stalwart_synced is False
        assert "no rights" in mailbox.sync_error
        # Le verrou est libéré même en cas d'échec -> retry possible.
        assert cache.get(tasks.mailbox_lock_key(mailbox.id)) is None

    def test_existing_account_is_not_duplicated(self, mailbox):
        """Idempotence : si le compte existe déjà chez Stalwart, on ne le
        recrée pas — on récupère juste son id."""
        client = mock_client()
        client.query_account.return_value = "acc-existing"
        with patch("apps.stalwart.tasks.StalwartClient", return_value=client):
            tasks.sync_mailbox.apply(args=[mailbox.id])

        mailbox.refresh_from_db()
        client.create_account.assert_not_called()
        assert mailbox.stalwart_account_id == "acc-existing"
        assert mailbox.stalwart_synced is True

    def test_pending_password_applied_to_existing_account(self, mailbox):
        """Un mot de passe « en attente » (reset sur boîte non synchro) est
        appliqué même si le compte Stalwart existait déjà."""
        mailbox.initial_password = "NouveauMotDePasse123!"
        mailbox.save(update_fields=["initial_password"])
        client = mock_client()
        client.query_account.return_value = "acc-existing"
        with patch("apps.stalwart.tasks.StalwartClient", return_value=client):
            tasks.sync_mailbox.apply(args=[mailbox.id])

        mailbox.refresh_from_db()
        client.set_account_password.assert_called_once_with(
            "acc-existing", "NouveauMotDePasse123!"
        )
        assert mailbox.initial_password == ""


class TestRequeueUnsyncedMailboxes:
    def _stale(self, mailbox):
        Mailbox.objects.filter(pk=mailbox.pk).update(
            updated_at=timezone.now() - timedelta(minutes=10)
        )

    def test_enqueues_only_stale_unsynced_active(self, domain, db):
        synced = Mailbox.objects.create(
            domain=domain, local_part="ok", stalwart_synced=True
        )
        stale = Mailbox.objects.create(domain=domain, local_part="old")
        self._stale(stale)
        suspended = Mailbox.objects.create(
            domain=domain,
            local_part="susp",
            status=Mailbox.Status.SUSPENDED,
        )
        self._stale(suspended)
        fresh = Mailbox.objects.create(domain=domain, local_part="new")

        with patch.object(tasks.sync_mailbox, "delay") as delay:
            queued = tasks.requeue_unsynced_mailboxes()

        assert queued == 1
        delay.assert_called_once_with(stale.id)

    def test_skips_mailbox_with_lock_held(self, domain):
        stale = Mailbox.objects.create(domain=domain, local_part="old")
        self._stale(stale)
        cache.add(tasks.mailbox_lock_key(stale.id), 1, timeout=600)

        with patch.object(tasks.sync_mailbox, "delay") as delay:
            queued = tasks.requeue_unsynced_mailboxes()

        assert queued == 0
        delay.assert_not_called()


class TestResetPasswordUnsynced:
    def test_unsynced_mailbox_triggers_sync_and_pending_password(
        self, api, admin, mailbox, django_capture_on_commit_callbacks
    ):
        """reset_password sur une boîte non synchronisée : 202 + mot de
        passe mémorisé + tâche de synchro relancée (plus de 409)."""
        api.force_authenticate(admin)
        with (
            patch("apps.mailboxes.views.sync_mailbox") as task_mock,
            django_capture_on_commit_callbacks(execute=True),
        ):
            resp = api.post(
                f"/api/mailboxes/{mailbox.id}/reset_password/",
                {"password": "NouveauMotDePasse123!"},
                format="json",
            )
        assert resp.status_code == 202
        mailbox.refresh_from_db()
        assert mailbox.initial_password == "NouveauMotDePasse123!"
        task_mock.delay.assert_called_once_with(mailbox.id)

    def test_synced_mailbox_resets_directly(self, api, admin, mailbox):
        mailbox.stalwart_account_id = "acc1"
        mailbox.stalwart_synced = True
        mailbox.save()
        api.force_authenticate(admin)
        client = MagicMock()
        with (
            patch("apps.mailboxes.views.StalwartClient", return_value=client),
            patch("apps.mailboxes.views.sync_mailbox") as task_mock,
        ):
            resp = api.post(
                f"/api/mailboxes/{mailbox.id}/reset_password/",
                {"password": "NouveauMotDePasse123!"},
                format="json",
            )
        assert resp.status_code == 200
        client.set_account_password.assert_called_once_with(
            "acc1", "NouveauMotDePasse123!"
        )
        task_mock.delay.assert_not_called()


class TestResyncEndpoint:
    def test_resync_enqueues_sync(
        self, api, admin, mailbox, django_capture_on_commit_callbacks
    ):
        api.force_authenticate(admin)
        with (
            patch("apps.mailboxes.views.sync_mailbox") as task_mock,
            django_capture_on_commit_callbacks(execute=True),
        ):
            resp = api.post(f"/api/mailboxes/{mailbox.id}/resync/")
        assert resp.status_code == 202
        task_mock.delay.assert_called_once_with(mailbox.id)
