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

model ,LABELS = load_model("mental_health_model/mental_health_model.pt")

class DiaryEntryViewSet(viewsets.ModelViewSet):
    serializer_class = DiaryEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DiaryEntry.objects.filter(user=self.request.user).order_by('-date')

    def perform_create(self, serializer):
        title = serializer.validated_data.get('title', '')
        content = serializer.validated_data.get('content', '')
        text = f"{title} {content}".strip()

        # Get full prediction scores
        full_result = predict(text, model, tokenizer, LABELS)

        # Sort and keep top 5 emotions
        top_5_result = dict(sorted(full_result.items(), key=lambda item: item[1], reverse=True)[:5])

        # Calculate the total score of top 5 for normalization
        total_score = sum(top_5_result.values())

        # Convert to percentage and round
        percentage_result = {
            label: round((score / total_score) * 100, 2) for label, score in top_5_result.items()
        }

        # Save entry with percentage-based result
        serializer.save(user=self.request.user, result=percentage_result)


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

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def latest_result(request):
    latest_entry = (
        DiaryEntry.objects.filter(user=request.user)
        .order_by('-date')
        .first()
    )
    if latest_entry is not None:
        return Response(
            latest_entry.result
        )
    else:
        return Response({'detail': 'No entries found.'}, status=404)