# journify_backend/diary/views.py

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import DiaryEntry
from .serializers import DiaryEntrySerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from mental_health_model.model import load_model, predict, tokenizer  # Adjust if needed

LABELS = [
    "admiration", "amusement", "anger", "annoyance", "approval", "caring",
    "confusion", "curiosity", "desire", "disappointment", "disapproval",
    "disgust", "embarrassment", "excitement", "fear", "gratitude", "grief",
    "joy", "love", "nervousness", "optimism", "pride", "realization",
    "relief", "remorse", "sadness", "surprise", "neutral"
]

model = load_model("mental_health_model/mental_health_model.pt")

class DiaryEntryViewSet(viewsets.ModelViewSet):
    serializer_class = DiaryEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DiaryEntry.objects.filter(user=self.request.user).order_by('-date')

    def perform_create(self, serializer):
        title = serializer.validated_data.get('title', '')
        content = serializer.validated_data.get('content', '')
        text = f"{title} {content}".strip()

        prediction_result = predict(text, model, tokenizer, LABELS)
        serializer.save(user=self.request.user, result=prediction_result)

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
