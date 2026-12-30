import re

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Mailbox

# Pas de point en fin ni de « .. » consécutifs — Stalwart les refuse.
LOCAL_PART_RE = re.compile(r"^[a-z0-9][a-z0-9_%+-]*(?:\.[a-z0-9_%+-]+)*$")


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
            "sync_error",
            "owner",
            "password",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "address",
            "stalwart_synced",
            "sync_error",
            "created_at",
            "updated_at",
        ]

    def validate_local_part(self, value: str) -> str:
        value = value.strip().lower()
        if not LOCAL_PART_RE.match(value):
            raise serializers.ValidationError(
                "Partie locale invalide (lettres, chiffres, . _ % + - autorisés)."
            )
        return value

    def validate_password(self, value: str) -> str:
        # Même politique que les comptes plateforme : 12+ caractères,
        # pas de mot de passe courant, pas entièrement numérique.
        if value:
            validate_password(value)
        return value

    def create(self, validated_data):
        validated_data["initial_password"] = validated_data.pop("password", "")
        # Quota par défaut du domaine si aucun quota explicite n'est donné.
        if validated_data.get("quota_bytes") is None:
            default = validated_data["domain"].default_quota_bytes
            if default is not None:
                validated_data["quota_bytes"] = default
        return super().create(validated_data)


class QuotaSerializer(serializers.Serializer):
    quota_bytes = serializers.IntegerField(min_value=0)


class PasswordResetSerializer(serializers.Serializer):
    password = serializers.CharField(min_length=12)

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value
