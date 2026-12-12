from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authentication.permissions import (
    IsStaffRole,
    is_full_access,
    scope_domains,
    scope_mailboxes,
)
from apps.stalwart.client import StalwartClient
from apps.users.models import PlatformUser


class DashboardView(APIView):
    """Tableau de bord : réservé aux rôles d'administration.

    Un gestionnaire de domaine ne voit que les statistiques de ses domaines.
    """

    permission_classes = [IsStaffRole]

    def get(self, request):
        domains = scope_domains(request.user)
        mailboxes = scope_mailboxes(request.user)
        return Response(
            {
                "domains": {
                    "total": domains.count(),
                    "active": domains.filter(status="active").count(),
                    "suspended": domains.filter(status="suspended").count(),
                },
                "mailboxes": {
                    "total": mailboxes.count(),
                    "active": mailboxes.filter(status="active").count(),
                    "suspended": mailboxes.filter(status="suspended").count(),
                    "synced": mailboxes.filter(stalwart_synced=True).count(),
                },
                "users": (
                    {"total": PlatformUser.objects.count()}
                    if is_full_access(request.user)
                    else {}
                ),
                "stalwart": StalwartClient().health(),
            }
        )
