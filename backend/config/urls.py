from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health(_request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("api/health/", health),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
    path("api/auth/", include("apps.authentication.urls")),
    path("api/", include("apps.users.urls")),
    path("api/", include("apps.domains.urls")),
    path("api/", include("apps.mailboxes.urls")),
    path("api/", include("apps.aliases.urls")),
    path("api/", include("apps.statistics.urls")),
    path("api/", include("apps.audit.urls")),
    path("django-admin/", admin.site.urls),
]
