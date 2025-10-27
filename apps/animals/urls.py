from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.animals.views import AnimalViewSet, CorralViewSet, PatternDemoViewSet

router = DefaultRouter()
router.register(r'animals', AnimalViewSet)
router.register(r'corrals', CorralViewSet)
router.register(r'patterns-demo', PatternDemoViewSet, basename='patterns-demo')

urlpatterns = [
    path('', include(router.urls)),
]