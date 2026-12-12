"""Tests de sécurité : permissions par rôle, périmètre des domaines,
throttling de connexion et journal d'audit."""

import pytest
from django.core.cache import cache

from apps.audit.models import AuditLog
from apps.mailboxes.models import Mailbox
from apps.users.models import PlatformUser

pytestmark = pytest.mark.django_db


def auth(api, user):
    api.force_authenticate(user=user)
    return api


# --- Accès anonyme ------------------------------------------------------------


def test_anonymous_denied(api):
    assert api.get("/api/domains/").status_code == 401
    assert api.get("/api/mailboxes/").status_code == 401
    assert api.get("/api/audit-logs/").status_code == 401


# --- Rôle "user" ---------------------------------------------------------------


def test_user_cannot_list_domains(api, simple_user, domain):
    assert auth(api, simple_user).get("/api/domains/").status_code == 403


def test_user_sees_only_own_mailboxes(api, simple_user, mailbox, other_domain):
    Mailbox.objects.create(domain=other_domain, local_part="mallory")
    mailbox.owner = simple_user
    mailbox.save()

    res = auth(api, simple_user).get("/api/mailboxes/")
    assert res.status_code == 200
    addresses = [m["local_part"] for m in res.json()["results"]]
    assert addresses == ["alice"]


def test_user_cannot_create_mailbox(api, simple_user, domain):
    res = auth(api, simple_user).post(
        "/api/mailboxes/", {"domain": domain.id, "local_part": "hack"}
    )
    assert res.status_code == 403


def test_user_cannot_manage_users(api, simple_user):
    res = auth(api, simple_user).get("/api/users/")
    assert res.status_code == 403


# --- Rôle "domain_manager" ------------------------------------------------------


def test_domain_manager_sees_only_assigned_domains(
    api, assigned, domain, other_domain
):
    res = auth(api, assigned).get("/api/domains/")
    assert res.status_code == 200
    names = [d["name"] for d in res.json()["results"]]
    assert names == ["example.test"]


def test_domain_manager_cannot_create_domain(api, assigned):
    res = auth(api, assigned).post("/api/domains/", {"name": "new.test"})
    assert res.status_code == 403


def test_domain_manager_can_create_mailbox_in_scope(api, assigned, domain):
    res = auth(api, assigned).post(
        "/api/mailboxes/", {"domain": domain.id, "local_part": "bob"}
    )
    assert res.status_code == 201


def test_domain_manager_cannot_create_mailbox_out_of_scope(api, assigned, other_domain):
    res = auth(api, assigned).post(
        "/api/mailboxes/", {"domain": other_domain.id, "local_part": "bob"}
    )
    assert res.status_code == 403


def test_domain_manager_cannot_access_users(api, assigned):
    assert auth(api, assigned).get("/api/users/").status_code == 403


# --- Rôles admin / super_admin ---------------------------------------------------


def test_admin_full_domain_access(api, admin, domain, other_domain):
    res = auth(api, admin).get("/api/domains/")
    assert res.status_code == 200
    assert res.json()["count"] == 2


def test_admin_can_create_domain(api, admin):
    res = auth(api, admin).post("/api/domains/", {"name": "new.test"})
    assert res.status_code == 201


def test_admin_cannot_create_super_admin(api, admin):
    res = auth(api, admin).post(
        "/api/users/",
        {
            "username": "evil",
            "email": "evil@test.dev",
            "password": "ComplexPass123!",
            "role": "super_admin",
        },
    )
    assert res.status_code == 400


def test_admin_cannot_modify_super_admin(api, admin, super_admin):
    res = auth(api, admin).patch(
        f"/api/users/{super_admin.id}/", {"is_suspended": True}
    )
    assert res.status_code == 403


def test_super_admin_can_manage_super_admin(api, super_admin):
    other = PlatformUser.objects.create(
        username="admin2", email="a2@test.dev", role="super_admin"
    )
    res = auth(api, super_admin).patch(
        f"/api/users/{other.id}/", {"is_suspended": True}
    )
    assert res.status_code == 200


def test_audit_logs_restricted_to_admins(api, admin, domain_manager):
    assert auth(api, admin).get("/api/audit-logs/").status_code == 200
    assert auth(api, domain_manager).get("/api/audit-logs/").status_code == 403


# --- Journal d'audit -------------------------------------------------------------


def test_domain_create_writes_audit_log(api, admin):
    auth(api, admin).post("/api/domains/", {"name": "logged.test"})
    log = AuditLog.objects.get(action="domain.create")
    assert log.actor == admin
    assert "logged.test" in log.target


# --- Connexion : suspension, brute-force, audit -------------------------------------


def test_suspended_user_cannot_login(api, simple_user):
    simple_user.is_suspended = True
    simple_user.save()
    res = api.post(
        "/api/auth/login/",
        {"email": simple_user.email, "password": "Test1234!x"},
    )
    assert res.status_code == 400


def test_failed_login_is_audited(api, simple_user):
    api.post("/api/auth/login/", {"email": simple_user.email, "password": "wrong"})
    assert AuditLog.objects.filter(
        action="auth.login_failed", target=simple_user.email
    ).exists()


def test_login_throttled_after_5_attempts(api, simple_user):
    cache.clear()
    for _ in range(5):
        api.post(
            "/api/auth/login/", {"email": simple_user.email, "password": "wrong"}
        )
    res = api.post(
        "/api/auth/login/", {"email": simple_user.email, "password": "wrong"}
    )
    assert res.status_code == 429
    cache.clear()
