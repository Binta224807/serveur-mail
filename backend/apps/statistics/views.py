from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.domains.models import Domain
from apps.mailboxes.models import Mailbox
from apps.stalwart.client import StalwartClient
from apps.users.models import PlatformUser


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "domains": {
                    "total": Domain.objects.count(),
                    "active": Domain.objects.filter(status="active").count(),
                    "suspended": Domain.objects.filter(status="suspended").count(),
                },
                "mailboxes": {
                    "total": Mailbox.objects.count(),
                    "active": Mailbox.objects.filter(status="active").count(),
                    "suspended": Mailbox.objects.filter(status="suspended").count(),
                    "synced": Mailbox.objects.filter(stalwart_synced=True).count(),
                },
                "users": {"total": PlatformUser.objects.count()},
                "stalwart": StalwartClient().health(),
            }
        )
