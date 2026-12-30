from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.audit.services import log_action
from apps.authentication.permissions import (
    IsStaffOrReadOnlyOwner,
    check_domain_write,
    scope_mailboxes,
)
from apps.stalwart.client import StalwartClient, StalwartError
from apps.stalwart.tasks import (
    delete_stalwart_account,
    sync_mailbox,
)

from .models import Mailbox
from .serializers import (
    MailboxSerializer,
    PasswordResetSerializer,
    QuotaSerializer,
)


class MailboxViewSet(viewsets.ModelViewSet):
    serializer_class = MailboxSerializer
    permission_classes = [IsStaffOrReadOnlyOwner]
    filterset_fields = ["domain", "status", "owner"]
    search_fields = ["local_part", "display_name"]

    def get_queryset(self):
        return scope_mailboxes(self.request.user).select_related("domain", "owner")

    def _check_domain_scope(self, serializer):
        domain = serializer.validated_data.get("domain")
        if domain and not check_domain_write(self.request.user, domain.id):
            raise PermissionDenied(
                "Ce domaine n'est pas dans votre périmètre de gestion."
            )

    def perform_create(self, serializer):
        self._check_domain_scope(serializer)
        mailbox = serializer.save()
        log_action(self.request, "mailbox.create", mailbox)
        # Ne déclencher la synchro qu'après commit : évite une tâche Celery
        # qui tournerait sur une ligne pas encore visible (ou annulée).
        transaction.on_commit(lambda: sync_mailbox.delay(mailbox.id))

    def perform_update(self, serializer):
        # Un domain_manager ne peut pas déplacer une boîte vers un domaine
        # hors de son périmètre.
        self._check_domain_scope(serializer)
        mailbox = serializer.save()
        log_action(self.request, "mailbox.update", mailbox)

    def perform_destroy(self, instance):
        account_id = instance.stalwart_account_id
        log_action(self.request, "mailbox.delete", instance)
        instance.delete()
        if account_id:
            transaction.on_commit(
                lambda: delete_stalwart_account.delay(account_id)
            )

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        mailbox = self.get_object()
        mailbox.status = Mailbox.Status.SUSPENDED
        mailbox.save(update_fields=["status", "updated_at"])
        log_action(request, "mailbox.suspend", mailbox)
        # La suspension côté Stalwart passe par la désactivation du compte
        # (rôle) — implémentée via update quand l'API le permettra.
        return Response(self.get_serializer(mailbox).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        mailbox = self.get_object()
        mailbox.status = Mailbox.Status.ACTIVE
        mailbox.save(update_fields=["status", "updated_at"])
        log_action(request, "mailbox.activate", mailbox)
        return Response(self.get_serializer(mailbox).data)

    @action(detail=True, methods=["post"])
    def resync(self, request, pk=None):
        """Relance la synchronisation Stalwart d'une boîte (idempotent)."""
        mailbox = self.get_object()
        log_action(request, "mailbox.resync", mailbox)
        transaction.on_commit(lambda: sync_mailbox.delay(mailbox.id))
        return Response(
            {"detail": "Synchronisation relancée."}, status=status.HTTP_202_ACCEPTED
        )

    @action(detail=True, methods=["post"])
    def reset_password(self, request, pk=None):
        mailbox = self.get_object()
        ser = PasswordResetSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        if not mailbox.stalwart_account_id:
            # Boîte pas encore créée côté Stalwart : on mémorise le mot de
            # passe comme « en attente » et on relance la synchro — il sera
            # appliqué dès que le compte existera (voir sync_mailbox).
            mailbox.initial_password = ser.validated_data["password"]
            mailbox.save(update_fields=["initial_password", "updated_at"])
            log_action(request, "mailbox.reset_password_pending", mailbox)
            transaction.on_commit(lambda: sync_mailbox.delay(mailbox.id))
            return Response(
                {
                    "detail": "Compte pas encore synchronisé — synchronisation "
                    "relancée, mot de passe appliqué à la création."
                },
                status=status.HTTP_202_ACCEPTED,
            )
        try:
            StalwartClient().set_account_password(
                mailbox.stalwart_account_id, ser.validated_data["password"]
            )
        except StalwartError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        log_action(request, "mailbox.reset_password", mailbox)
        return Response({"detail": "Mot de passe réinitialisé."})

    @action(detail=True, methods=["post"])
    def set_quota(self, request, pk=None):
        mailbox = self.get_object()
        ser = QuotaSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        mailbox.quota_bytes = ser.validated_data["quota_bytes"]
        mailbox.save(update_fields=["quota_bytes", "updated_at"])
        if mailbox.stalwart_account_id:
            try:
                StalwartClient().set_account_quota(
                    mailbox.stalwart_account_id, mailbox.quota_bytes
                )
            except StalwartError as exc:
                return Response(
                    {"detail": f"Quota enregistré localement, synchro Stalwart en échec : {exc}"},
                    status=status.HTTP_202_ACCEPTED,
                )
        return Response(self.get_serializer(mailbox).data)

    @action(detail=True, methods=["get"])
    def usage(self, request, pk=None):
        """Espace utilisé réel, lu depuis Stalwart."""
        mailbox = self.get_object()
        if not mailbox.stalwart_account_id:
            return Response(
                {"detail": "Compte non synchronisé."},
                status=status.HTTP_409_CONFLICT,
            )
        try:
            account = StalwartClient().get_account(mailbox.stalwart_account_id)
        except StalwartError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response(
            {
                "used_bytes": (account or {}).get("usedDiskQuota", 0),
                "quota_bytes": mailbox.quota_bytes,
            }
        )
