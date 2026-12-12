from rest_framework.routers import DefaultRouter

from .views import AliasViewSet

router = DefaultRouter()
router.register("aliases", AliasViewSet, basename="alias")

urlpatterns = router.urls
