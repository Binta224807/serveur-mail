"""Tests de la politique de mot de passe (boîtes mail + comptes plateforme)."""

import pytest

from apps.mailboxes.models import Mailbox


@pytest.mark.django_db
class TestMailboxPasswordPolicy:
    def test_create_mailbox_rejects_common_password(self, api, admin, domain):
        api.force_authenticate(admin)
        resp = api.post(
            "/api/mailboxes/",
            {
                "domain": domain.id,
                "local_part": "weak",
                "password": "password12345",
            },
            format="json",
        )
        assert resp.status_code == 400

    def test_create_mailbox_rejects_numeric_password(self, api, admin, domain):
        api.force_authenticate(admin)
        resp = api.post(
            "/api/mailboxes/",
            {
                "domain": domain.id,
                "local_part": "weak",
                "password": "123456789012",
            },
            format="json",
        )
        assert resp.status_code == 400

    def test_create_mailbox_accepts_strong_password(self, api, admin, domain):
        api.force_authenticate(admin)
        resp = api.post(
            "/api/mailboxes/",
            {
                "domain": domain.id,
                "local_part": "strong",
                "password": "Xk9#mQ2$vLp8!nR4",
            },
            format="json",
        )
        assert resp.status_code == 201

    def test_reset_password_rejects_weak_password(self, api, admin, mailbox):
        api.force_authenticate(admin)
        resp = api.post(
            f"/api/mailboxes/{mailbox.id}/reset_password/",
            {"password": "123456789012"},
            format="json",
        )
        assert resp.status_code == 400

    def test_reset_password_accepts_strong_password(
        self, api, admin, mailbox
    ):
        mailbox.stalwart_account_id = "acc1"
        mailbox.stalwart_synced = True
        mailbox.save()
        api.force_authenticate(admin)
        from unittest.mock import MagicMock, patch

        with patch("apps.mailboxes.views.StalwartClient", return_value=MagicMock()):
            resp = api.post(
                f"/api/mailboxes/{mailbox.id}/reset_password/",
                {"password": "Xk9#mQ2$vLp8!nR4"},
                format="json",
            )
        assert resp.status_code == 200
