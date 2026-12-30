from django.db import transaction
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.audit.services import log_action
from apps.authentication.permissions import IsStaffRole, is_full_access, scope_domains

from .models import Domain
from .serializers import DomainSerializer
from .services import check_dns, check_ownership, expected_dns


class DomainViewSet(viewsets.ModelViewSet):
    serializer_class = DomainSerializer
    permission_classes = [IsStaffRole]
    filterset_fields = ["status"]
    search_fields = ["name"]

    def get_queryset(self):
        return scope_domains(self.request.user)

    def _require_admin(self):
        """Création, suppression et suspension de domaines : réservé aux
        administrateurs — le gestionnaire de domaine a un accès en lecture."""
        if not is_full_access(self.request.user):
            raise PermissionDenied(
                "Seuls les administrateurs peuvent modifier les domaines."
            )

    def perform_create(self, serializer):
        self._require_admin()
        domain = serializer.save()
        log_action(self.request, "domain.create", domain)
        from apps.stalwart.tasks import sync_domain

        transaction.on_commit(lambda: sync_domain.delay(domain.id))

    def perform_update(self, serializer):
        self._require_admin()
        domain = serializer.save()
        log_action(self.request, "domain.update", domain)

    def perform_destroy(self, instance):
        self._require_admin()
        log_action(self.request, "domain.delete", instance)
        instance.delete()

    @action(detail=True, methods=["post"])
    def check_dns(self, request, pk=None):
        domain = self.get_object()
        domain.dns_status = check_dns(domain.name)
        domain.save(update_fields=["dns_status", "updated_at"])
        return Response(domain.dns_status)

    @action(detail=True, methods=["get"])
    def dns_instructions(self, request, pk=None):
        domain = self.get_object()
        return Response(expected_dns(domain.name, domain.verification_token))

    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        """Vérifie la propriété du domaine via l'enregistrement TXT de
        vérification. Accessible au gestionnaire du domaine."""
        domain = self.get_object()
        verified = check_ownership(domain.name, domain.verification_token)
        if verified and not domain.is_verified:
            domain.is_verified = True
            domain.save(update_fields=["is_verified", "updated_at"])
            log_action(request, "domain.verify", domain)
        return Response({"verified": domain.is_verified})

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        self._require_admin()
        domain = self.get_object()
        domain.status = Domain.Status.SUSPENDED
        domain.save(update_fields=["status", "updated_at"])
        log_action(request, "domain.suspend", domain)
        return Response(self.get_serializer(domain).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        self._require_admin()
        domain = self.get_object()
        domain.status = Domain.Status.ACTIVE
        domain.save(update_fields=["status", "updated_at"])
        log_action(request, "domain.activate", domain)
        return Response(self.get_serializer(domain).data)
