from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from rest_framework import serializers

from apps.domains.models import Domain
from apps.mailboxes.models import Mailbox
from apps.mailboxes.serializers import LOCAL_PART_RE

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Connexion par e-mail : USERNAME_FIELD du modèle est déjà `email`,
    SimpleJWT réutilise ce champ automatiquement."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        if self.user.is_suspended or not self.user.is_active:
            raise serializers.ValidationError("Ce compte est suspendu.")
        data["user"] = {
            "id": self.user.id,
            "email": self.user.email,
            "username": self.user.username,
            "role": self.user.role,
        }
        return data


class RegistrationSerializer(serializers.Serializer):
    """Auto-inscription publique : crée une boîte mail (compte Stalwart)
    sur un domaine ayant explicitement activé l'inscription.

    Ne crée JAMAIS de compte plateforme : l'utilisateur se connecte
    directement au webmail avec l'adresse + mot de passe de sa boîte.
    """

    domain = serializers.PrimaryKeyRelatedField(
        queryset=Domain.objects.filter(status=Domain.Status.ACTIVE),
        error_messages={"does_not_exist": "Domaine inconnu ou indisponible."},
    )
    local_part = serializers.CharField(max_length=64)
    password = serializers.CharField(min_length=12, write_only=True)
    password_confirm = serializers.CharField(min_length=12, write_only=True)

    def validate_domain(self, domain: Domain) -> Domain:
        if not domain.allow_self_registration:
            raise serializers.ValidationError(
                "L'inscription n'est pas ouverte sur ce domaine."
            )
        return domain

    def validate_local_part(self, value: str) -> str:
        value = value.strip().lower()
        if not LOCAL_PART_RE.match(value):
            raise serializers.ValidationError(
                "Partie locale invalide (lettres, chiffres, . _ % + - autorisés)."
            )
        return value

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError(
                {"password_confirm": "Les deux mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        from apps.stalwart.tasks import sync_mailbox

        domain = validated_data["domain"]
        local_part = validated_data["local_part"]
        if Mailbox.objects.filter(domain=domain, local_part=local_part).exists():
            raise serializers.ValidationError(
                {"local_part": "Cette adresse e-mail est déjà utilisée."}
            )
        try:
            with transaction.atomic():
                mailbox = Mailbox.objects.create(
                    domain=domain,
                    local_part=local_part,
                    status=Mailbox.Status.PENDING,
                    initial_password=validated_data["password"],
                )
        except IntegrityError:
            raise serializers.ValidationError(
                {"local_part": "Cette adresse e-mail est déjà utilisée."}
            )
        transaction.on_commit(lambda: sync_mailbox.delay(mailbox.id))
        return mailbox
