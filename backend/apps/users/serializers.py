from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import DomainAssignment, PlatformUser


class PlatformUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformUser
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "is_suspended",
            "date_joined",
            "last_login",
        ]
        read_only_fields = ["id", "date_joined", "last_login"]


class PlatformUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=12)

    class Meta:
        model = PlatformUser
        fields = ["username", "email", "password", "first_name", "last_name", "role"]

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = PlatformUser(**validated_data)
        user.set_password(password)
        user.save()
        return user


class DomainAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = DomainAssignment
        fields = ["id", "user", "domain"]
