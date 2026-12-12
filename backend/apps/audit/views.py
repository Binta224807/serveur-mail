from rest_framework import viewsets

from apps.authentication.permissions import IsPlatformAdmin

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Journal d'audit : réservé aux administrateurs, lecture seule."""

    queryset = AuditLog.objects.select_related("actor")
    serializer_class = AuditLogSerializer
    permission_classes = [IsPlatformAdmin]
    filterset_fields = ["action", "actor"]
    search_fields = ["target", "action"]
