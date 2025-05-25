# journify_backend/diary/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DiaryEntryViewSet

router = DefaultRouter()
router.register(r'entries', DiaryEntryViewSet, basename='diaryentry')

urlpatterns = [
    path('', include(router.urls)),
]
