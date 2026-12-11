from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Domain
from .serializers import DomainSerializer
from .services import check_dns, expected_dns


class DomainViewSet(viewsets.ModelViewSet):
    queryset = Domain.objects.all()
    serializer_class = DomainSerializer
    filterset_fields = ["status"]
    search_fields = ["name"]

    def perform_create(self, serializer):
        domain = serializer.save()
        from apps.stalwart.tasks import sync_domain

        sync_domain.delay(domain.id)

    @action(detail=True, methods=["post"])
    def check_dns(self, request, pk=None):
        domain = self.get_object()
        domain.dns_status = check_dns(domain.name)
        domain.save(update_fields=["dns_status", "updated_at"])
        return Response(domain.dns_status)

    @action(detail=True, methods=["get"])
    def dns_instructions(self, request, pk=None):
        domain = self.get_object()
        return Response(expected_dns(domain.name))

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        domain = self.get_object()
        domain.status = Domain.Status.SUSPENDED
        domain.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(domain).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        domain = self.get_object()
        domain.status = Domain.Status.ACTIVE
        domain.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(domain).data)
