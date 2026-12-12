from rest_framework import serializers, viewsets
from rest_framework.exceptions import PermissionDenied

from apps.audit.services import log_action
from apps.authentication.permissions import IsPlatformAdmin

from .models import DomainAssignment, PlatformUser
from .serializers import (
    DomainAssignmentSerializer,
    PlatformUserCreateSerializer,
    PlatformUserSerializer,
)


class PlatformUserViewSet(viewsets.ModelViewSet):
    """Gestion des comptes de la plateforme — réservée aux administrateurs.

    Seul un super_admin peut créer ou modifier un autre super_admin.
    """

    queryset = PlatformUser.objects.all().order_by("id")
    permission_classes = [IsPlatformAdmin]
    filterset_fields = ["role", "is_active", "is_suspended"]
    search_fields = ["email", "username", "first_name", "last_name"]

    def get_serializer_class(self):
        if self.action == "create":
            return PlatformUserCreateSerializer
        return PlatformUserSerializer

    def _check_super_admin_guard(self, role=None, target=None):
        if self.request.user.role == PlatformUser.Role.SUPER_ADMIN:
            return
        if role == PlatformUser.Role.SUPER_ADMIN:
            raise serializers.ValidationError(
                {"role": "Seul un super administrateur peut attribuer ce rôle."}
            )
        if target and target.role == PlatformUser.Role.SUPER_ADMIN:
            raise PermissionDenied(
                "Seul un super administrateur peut modifier ce compte."
            )

    def perform_create(self, serializer):
        self._check_super_admin_guard(
            role=serializer.validated_data.get("role")
        )
        user = serializer.save()
        log_action(self.request, "user.create", user)

    def perform_update(self, serializer):
        self._check_super_admin_guard(
            role=serializer.validated_data.get("role"),
            target=self.get_object(),
        )
        user = serializer.save()
        log_action(self.request, "user.update", user)

    def perform_destroy(self, instance):
        self._check_super_admin_guard(target=instance)
        if instance == self.request.user:
            raise PermissionDenied("Impossible de supprimer son propre compte.")
        log_action(self.request, "user.delete", instance)
        instance.delete()


class DomainAssignmentViewSet(viewsets.ModelViewSet):
    queryset = DomainAssignment.objects.select_related("user", "domain")
    serializer_class = DomainAssignmentSerializer
    permission_classes = [IsPlatformAdmin]
    filterset_fields = ["user", "domain"]
