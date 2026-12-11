from rest_framework.routers import DefaultRouter

from .views import DomainViewSet

router = DefaultRouter()
router.register("domains", DomainViewSet)

urlpatterns = router.urls
