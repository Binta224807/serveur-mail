from rest_framework import viewsets

from .models import DomainAssignment, PlatformUser
from .serializers import (
    DomainAssignmentSerializer,
    PlatformUserCreateSerializer,
    PlatformUserSerializer,
)


class PlatformUserViewSet(viewsets.ModelViewSet):
    queryset = PlatformUser.objects.all().order_by("id")
    filterset_fields = ["role", "is_active", "is_suspended"]
    search_fields = ["email", "username", "first_name", "last_name"]

    def get_serializer_class(self):
        if self.action == "create":
            return PlatformUserCreateSerializer
        return PlatformUserSerializer


class DomainAssignmentViewSet(viewsets.ModelViewSet):
    queryset = DomainAssignment.objects.select_related("user", "domain")
    serializer_class = DomainAssignmentSerializer
    filterset_fields = ["user", "domain"]
