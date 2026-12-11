from rest_framework import serializers

from .models import Alias


class AliasSerializer(serializers.ModelSerializer):
    mailbox_address = serializers.CharField(source="mailbox.address", read_only=True)

    class Meta:
        model = Alias
        fields = ["id", "mailbox", "mailbox_address", "address", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_address(self, value: str) -> str:
        return value.strip().lower()
