from unittest.mock import patch

import pytest
from rest_framework.test import APIClient

from apps.domains.models import Domain
from apps.mailboxes.models import Mailbox
from apps.users.models import DomainAssignment, PlatformUser


@pytest.fixture(autouse=True)
def _no_celery():
    """Les tests unitaires ne doivent jamais toucher le broker ni Stalwart."""
    with (
        patch("apps.stalwart.tasks.sync_domain"),
        patch("apps.mailboxes.views.sync_mailbox"),
        patch("apps.mailboxes.views.delete_stalwart_account"),
        patch("apps.aliases.views.sync_aliases"),
    ):
        yield


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def make_user(db):
    def factory(email, role=PlatformUser.Role.USER, password="Test1234!x"):
        user = PlatformUser(username=email.split("@")[0], email=email, role=role)
        user.set_password(password)
        user.save()
        return user

    return factory


@pytest.fixture
def admin(make_user):
    return make_user("admin@platform.test", PlatformUser.Role.ADMIN)


@pytest.fixture
def super_admin(make_user):
    return make_user("root@platform.test", PlatformUser.Role.SUPER_ADMIN)


@pytest.fixture
def domain_manager(make_user):
    return make_user("manager@platform.test", PlatformUser.Role.DOMAIN_MANAGER)


@pytest.fixture
def simple_user(make_user):
    return make_user("user@platform.test", PlatformUser.Role.USER)


@pytest.fixture
def domain(db):
    return Domain.objects.create(name="example.test", status=Domain.Status.ACTIVE)


@pytest.fixture
def other_domain(db):
    return Domain.objects.create(name="other.test", status=Domain.Status.ACTIVE)


@pytest.fixture
def mailbox(db, domain):
    return Mailbox.objects.create(
        domain=domain, local_part="alice", status=Mailbox.Status.ACTIVE
    )


@pytest.fixture
def assigned(domain_manager, domain):
    DomainAssignment.objects.create(user=domain_manager, domain=domain)
    return domain_manager
