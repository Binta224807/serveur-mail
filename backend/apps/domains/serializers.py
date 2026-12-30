from rest_framework import serializers

from .models import Domain


class DomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domain
        fields = [
            "id",
            "name",
            "status",
            "dns_status",
            "dkim_selector",
            "stalwart_synced",
            "is_service_domain",
            "is_verified",
            "verification_token",
            "default_quota_bytes",
            "allow_self_registration",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "dns_status",
            "stalwart_synced",
            "is_verified",
            "verification_token",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value: str) -> str:
        return value.strip().lower()
