from rest_framework.routers import DefaultRouter

from .views import DomainAssignmentViewSet, PlatformUserViewSet

router = DefaultRouter()
router.register("users", PlatformUserViewSet)
router.register("domain-assignments", DomainAssignmentViewSet)

urlpatterns = router.urls
