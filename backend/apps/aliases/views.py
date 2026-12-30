from django.db import transaction
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied

from apps.audit.services import log_action
from apps.authentication.permissions import (
    IsStaffOrReadOnlyOwner,
    check_domain_write,
    scope_aliases,
)
from apps.stalwart.tasks import sync_aliases

from .models import Alias
from .serializers import AliasSerializer


class AliasViewSet(viewsets.ModelViewSet):
    serializer_class = AliasSerializer
    permission_classes = [IsStaffOrReadOnlyOwner]
    filterset_fields = ["mailbox", "is_active"]
    search_fields = ["address"]

    def get_queryset(self):
        return scope_aliases(self.request.user).select_related(
            "mailbox", "mailbox__domain"
        )

    def _check_scope(self, serializer):
        mailbox = serializer.validated_data.get("mailbox")
        if mailbox and not check_domain_write(
            self.request.user, mailbox.domain_id
        ):
            raise PermissionDenied(
                "Cette boîte n'est pas dans votre périmètre de gestion."
            )

    def _resync(self, alias: Alias) -> None:
        transaction.on_commit(
            lambda: sync_aliases.delay(alias.mailbox_id)
        )

    def perform_create(self, serializer):
        self._check_scope(serializer)
        alias = serializer.save()
        log_action(self.request, "alias.create", alias)
        self._resync(alias)

    def perform_update(self, serializer):
        self._check_scope(serializer)
        alias = serializer.save()
        log_action(self.request, "alias.update", alias)
        self._resync(alias)

    def perform_destroy(self, instance):
        mailbox_id = instance.mailbox_id
        log_action(self.request, "alias.delete", instance)
        instance.delete()
        transaction.on_commit(lambda: sync_aliases.delay(mailbox_id))
