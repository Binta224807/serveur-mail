import re

from rest_framework import serializers

from .models import Mailbox

LOCAL_PART_RE = re.compile(r"^[a-z0-9][a-z0-9._%+-]*$")


class MailboxSerializer(serializers.ModelSerializer):
    address = serializers.ReadOnlyField()
    password = serializers.CharField(
        write_only=True, min_length=12, required=False, allow_blank=True
    )

    class Meta:
        model = Mailbox
        fields = [
            "id",
            "domain",
            "local_part",
            "address",
            "display_name",
            "status",
            "quota_bytes",
            "stalwart_synced",
            "owner",
            "password",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "address", "stalwart_synced", "created_at", "updated_at"]

    def validate_local_part(self, value: str) -> str:
        value = value.strip().lower()
        if not LOCAL_PART_RE.match(value):
            raise serializers.ValidationError(
                "Partie locale invalide (lettres, chiffres, . _ % + - autorisés)."
            )
        return value

    def create(self, validated_data):
        validated_data["initial_password"] = validated_data.pop("password", "")
        return super().create(validated_data)


class QuotaSerializer(serializers.Serializer):
    quota_bytes = serializers.IntegerField(min_value=0)


class PasswordResetSerializer(serializers.Serializer):
    password = serializers.CharField(min_length=12)
