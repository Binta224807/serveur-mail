from rest_framework import viewsets

from apps.stalwart.tasks import sync_aliases

from .models import Alias
from .serializers import AliasSerializer


class AliasViewSet(viewsets.ModelViewSet):
    queryset = Alias.objects.select_related("mailbox")
    serializer_class = AliasSerializer
    filterset_fields = ["mailbox", "is_active"]
    search_fields = ["address"]

    def _resync(self, alias: Alias) -> None:
        sync_aliases.delay(alias.mailbox_id)

    def perform_create(self, serializer):
        self._resync(serializer.save())

    def perform_update(self, serializer):
        self._resync(serializer.save())

    def perform_destroy(self, instance):
        mailbox_id = instance.mailbox_id
        instance.delete()
        sync_aliases.delay(mailbox_id)
