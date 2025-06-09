# journify_backend/diary/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DiaryEntryViewSet,user_profile,latest_result,latest_recommendation

router = DefaultRouter()
router.register(r'entries', DiaryEntryViewSet, basename='diaryentry')

urlpatterns = [
    path('', include(router.urls)),
    path('user/', user_profile),
    path('latest_result/',latest_result),
    path('latest_recommendation/', latest_recommendation, name='latest_recommendation'),
]
