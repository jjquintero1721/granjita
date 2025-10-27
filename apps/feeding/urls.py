from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.feeding.views import FoodTypeViewSet, FeedingScheduleViewSet, FeedingRecordViewSet

router = DefaultRouter()
router.register(r'food-types', FoodTypeViewSet)
router.register(r'schedules', FeedingScheduleViewSet)
router.register(r'records', FeedingRecordViewSet)

urlpatterns = [
    path('', include(router.urls)),
]