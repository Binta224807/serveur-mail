"""Tests de l'auto-inscription publique (création de boîte mail)."""

import pytest
from django.core.cache import cache

from apps.domains.models import Domain
from apps.mailboxes.models import Mailbox
from apps.users.models import PlatformUser


@pytest.fixture(autouse=True)
def _clear_throttle_cache():
    """Le throttle « register » (10/h) utilise le cache : on le vide entre
    les tests pour éviter les faux positifs 429."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def open_domain(db):
    return Domain.objects.create(
        name="open.test",
        status=Domain.Status.ACTIVE,
        allow_self_registration=True,
    )


@pytest.fixture
def closed_domain(db):
    return Domain.objects.create(
        name="closed.test",
        status=Domain.Status.ACTIVE,
        allow_self_registration=False,
    )


class TestRegisterDomains:
    def test_lists_only_open_active_domains(self, api, open_domain, closed_domain):
        resp = api.get("/api/auth/register/domains/")
        assert resp.status_code == 200
        names = [d["name"] for d in resp.json()]
        assert "open.test" in names
        assert "closed.test" not in names

    def test_no_auth_required(self, api, open_domain):
        # api sans force_authenticate = anonyme
        assert api.get("/api/auth/register/domains/").status_code == 200


class TestRegister:
    def _payload(self, domain, **kw):
        return {
            "domain": domain.id,
            "local_part": "nouveau",
            "password": "Xk9#mQ2$vLp8!nR4",
            "password_confirm": "Xk9#mQ2$vLp8!nR4",
            **kw,
        }

    def test_creates_mailbox_and_triggers_sync(
        self, api, open_domain, django_capture_on_commit_callbacks
    ):
        from unittest.mock import patch

        with (
            patch("apps.stalwart.tasks.sync_mailbox.delay") as delay,
            django_capture_on_commit_callbacks(execute=True),
        ):
            resp = api.post("/api/auth/register/", self._payload(open_domain))

        assert resp.status_code == 201
        mailbox = Mailbox.objects.get(domain=open_domain, local_part="nouveau")
        assert mailbox.status == Mailbox.Status.PENDING
        assert mailbox.stalwart_synced is False
        delay.assert_called_once_with(mailbox.id)
        # Jamais de compte plateforme via l'auto-inscription.
        assert PlatformUser.objects.count() == 0

    def test_rejects_closed_domain(self, api, closed_domain):
        resp = api.post("/api/auth/register/", self._payload(closed_domain))
        assert resp.status_code == 400
        assert not Mailbox.objects.filter(local_part="nouveau").exists()

    def test_rejects_duplicate_address(self, api, open_domain):
        Mailbox.objects.create(
            domain=open_domain, local_part="nouveau", status=Mailbox.Status.ACTIVE
        )
        resp = api.post("/api/auth/register/", self._payload(open_domain))
        assert resp.status_code == 400
        assert "déjà" in str(resp.json()).lower() or "already" in str(resp.json()).lower()

    def test_rejects_mismatched_passwords(self, api, open_domain):
        resp = api.post(
            "/api/auth/register/",
            self._payload(open_domain, password_confirm="AutreMotDePasse99!"),
        )
        assert resp.status_code == 400

    def test_rejects_weak_password(self, api, open_domain):
        resp = api.post(
            "/api/auth/register/",
            self._payload(open_domain, password="123456789012", password_confirm="123456789012"),
        )
        assert resp.status_code == 400

    def test_rejects_invalid_local_part(self, api, open_domain):
        resp = api.post(
            "/api/auth/register/",
            self._payload(open_domain, local_part="Pas Valide!"),
        )
        assert resp.status_code == 400


class TestAdminToggle:
    """L'administrateur active/désactive l'inscription par domaine."""

    def test_admin_can_enable_signup(self, api, admin, domain):
        api.force_authenticate(admin)
        resp = api.patch(
            f"/api/domains/{domain.id}/",
            {"allow_self_registration": True},
            format="json",
        )
        assert resp.status_code == 200
        domain.refresh_from_db()
        assert domain.allow_self_registration is True
        # Et le domaine apparaît alors dans la liste publique.
        pub = api.get("/api/auth/register/domains/")
        assert any(d["name"] == domain.name for d in pub.json())

    def test_admin_can_disable_signup(self, api, admin, domain):
        domain.allow_self_registration = True
        domain.save()
        api.force_authenticate(admin)
        resp = api.patch(
            f"/api/domains/{domain.id}/",
            {"allow_self_registration": False},
            format="json",
        )
        assert resp.status_code == 200
        domain.refresh_from_db()
        assert domain.allow_self_registration is False
        pub = api.get("/api/auth/register/domains/")
        assert not any(d["name"] == domain.name for d in pub.json())

    def test_non_admin_cannot_toggle(self, api, domain_manager, domain):
        from apps.users.models import DomainAssignment

        DomainAssignment.objects.create(user=domain_manager, domain=domain)
        api.force_authenticate(domain_manager)
        resp = api.patch(
            f"/api/domains/{domain.id}/",
            {"allow_self_registration": True},
            format="json",
        )
        assert resp.status_code == 403
