from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.audit.services import log_action, log_login
from apps.domains.models import Domain
from apps.users.serializers import PlatformUserSerializer

from .serializers import (
    EmailTokenObtainPairSerializer,
    RegistrationSerializer,
)


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = EmailTokenObtainPairSerializer
    # Protection brute-force : cf. REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["login"]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request, *args, **kwargs):
        try:
            response = super().post(request, *args, **kwargs)
        except Exception:
            log_login(request, request.data.get("email", ""), success=False)
            raise
        log_login(request, request.data.get("email", ""), success=True)
        return response


class RegisterDomainsView(APIView):
    """Domaines ouverts à l'auto-inscription (endpoint public)."""

    permission_classes = [AllowAny]

    def get(self, request):
        domains = Domain.objects.filter(
            status=Domain.Status.ACTIVE, allow_self_registration=True
        ).values("id", "name")
        return Response(list(domains))


class RegisterView(APIView):
    """Création publique de boîte mail (rôle « user » uniquement — jamais
    de compte plateforme, donc jamais d'accès administration)."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mailbox = serializer.save()
        return Response(
            {
                "address": mailbox.address,
                "detail": "Compte créé — la boîte est en cours d'activation "
                "sur le serveur mail (quelques secondes). Vous pourrez "
                "vous connecter au webmail avec cette adresse et votre mot "
                "de passe.",
            },
            status=status.HTTP_201_CREATED,
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(PlatformUserSerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        current = request.data.get("current_password", "")
        new = request.data.get("new_password", "")
        if not request.user.check_password(current):
            return Response(
                {"detail": "Mot de passe actuel incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(new) < 12:
            return Response(
                {"detail": "Le nouveau mot de passe doit faire au moins 12 caractères."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(new)
        request.user.save(update_fields=["password"])
        log_action(request, "user.change_password", request.user)
        return Response({"detail": "Mot de passe modifié."})
