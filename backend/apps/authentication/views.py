from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.audit.services import log_login
from apps.users.serializers import PlatformUserSerializer

from .serializers import EmailTokenObtainPairSerializer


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


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(PlatformUserSerializer(request.user).data)
