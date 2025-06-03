# journify_backend/diary/views.py

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import DiaryEntry
from .serializers import DiaryEntrySerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
class DiaryEntryViewSet(viewsets.ModelViewSet):
    serializer_class = DiaryEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only return entries belonging to the authenticated user
        return DiaryEntry.objects.filter(user=self.request.user).order_by('-date')

    def perform_create(self, serializer):
        # Automatically assign the current user to the diary entry
        serializer.save(user=self.request.user)

# view to return user info
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    user = request.user
    return Response({
        'username': user.username,
        'email': user.email,
        'date_joined': user.date_joined,
        'account_type': user.account_type
    })