"""Multi-domaines : vérification de propriété, quota par défaut,
domaine de service."""

from unittest.mock import patch

import pytest

from apps.domains.models import Domain
from apps.mailboxes.models import Mailbox

pytestmark = pytest.mark.django_db


def test_verification_token_generated(domain):
    assert len(domain.verification_token) == 32
    other = Domain.objects.create(name="second.test")
    assert other.verification_token != domain.verification_token


def test_verify_endpoint_success(api, admin, domain):
    api.force_authenticate(user=admin)
    with patch("apps.domains.views.check_ownership", return_value=True):
        res = api.post(f"/api/domains/{domain.id}/verify/")
    assert res.status_code == 200
    assert res.json()["verified"] is True
    domain.refresh_from_db()
    assert domain.is_verified


def test_verify_endpoint_fails_without_txt(api, admin, domain):
    api.force_authenticate(user=admin)
    with patch("apps.domains.views.check_ownership", return_value=False):
        res = api.post(f"/api/domains/{domain.id}/verify/")
    assert res.json()["verified"] is False
    domain.refresh_from_db()
    assert not domain.is_verified


def test_domain_manager_can_verify_assigned_domain(api, assigned, domain):
    api.force_authenticate(user=assigned)
    with patch("apps.domains.views.check_ownership", return_value=True):
        res = api.post(f"/api/domains/{domain.id}/verify/")
    assert res.status_code == 200


def test_default_quota_applied_on_mailbox_create(api, admin, domain):
    domain.default_quota_bytes = 5_000_000_000
    domain.save()
    api.force_authenticate(user=admin)
    res = api.post("/api/mailboxes/", {"domain": domain.id, "local_part": "carol"})
    assert res.status_code == 201
    assert Mailbox.objects.get(id=res.json()["id"]).quota_bytes == 5_000_000_000


def test_explicit_quota_overrides_domain_default(api, admin, domain):
    domain.default_quota_bytes = 5_000_000_000
    domain.save()
    api.force_authenticate(user=admin)
    res = api.post(
        "/api/mailboxes/",
        {"domain": domain.id, "local_part": "carol", "quota_bytes": 123},
    )
    assert Mailbox.objects.get(id=res.json()["id"]).quota_bytes == 123


def test_service_domain_flag(api, admin, domain):
    domain.is_service_domain = True
    domain.save()
    api.force_authenticate(user=admin)
    res = api.get("/api/domains/")
    flags = {d["name"]: d["is_service_domain"] for d in res.json()["results"]}
    assert flags["example.test"] is True
