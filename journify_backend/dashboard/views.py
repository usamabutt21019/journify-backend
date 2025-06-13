from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import DiaryEntry
from .serializers import DiaryEntrySerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from mental_health_model.model import load_model, predict, tokenizer
from .openrouter_recommendation import get_recommendation_from_llm
from django.http import HttpResponse
from .reports.report_generator import generate_report
from .openrouter_assessment import get_assessment_from_llm
from registration.models import User


LABELS = [
    "admiration", "amusement", "anger", "annoyance", "approval", "caring",
    "confusion", "curiosity", "desire", "disappointment", "disapproval",
    "disgust", "embarrassment", "excitement", "fear", "gratitude", "grief",
    "joy", "love", "nervousness", "optimism", "pride", "realization",
    "relief", "remorse", "sadness", "surprise", "neutral"
]

model, LABELS = load_model("mental_health_model/mental_health_model.pt")


class DiaryEntryViewSet(viewsets.ModelViewSet):
    serializer_class = DiaryEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DiaryEntry.objects.filter(user=self.request.user).order_by('-date')

    def perform_create(self, serializer):
        user = self.request.user
        title = serializer.validated_data.get('title', '')
        content = serializer.validated_data.get('content', '')
        text = f"{title} {content}".strip()

        # Step 1: Save the new entry first
        diary_entry = serializer.save(user=user)

        # Step 2: Run emotion prediction
        full_result = predict(text, model, tokenizer, LABELS)
        top_5_result = dict(sorted(full_result.items(), key=lambda item: item[1], reverse=True)[:5])
        total_score = sum(top_5_result.values())
        percentage_result = {
            label: round((score / total_score) * 100, 2) for label, score in top_5_result.items()
        }

        # Step 3: Get past entries, excluding this new one
        previous_entries = DiaryEntry.objects.filter(user=user).exclude(id=diary_entry.id).exclude(result=None)

        # Step 4: Compute average of previous emotion results
        avg_emotions = None
        if previous_entries.exists():
            emotion_totals = {}
            emotion_counts = {}

            for entry in previous_entries:
                for emotion, value in entry.result.items():
                    emotion_totals[emotion] = emotion_totals.get(emotion, 0) + value
                    emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1

            avg_emotions = {
                emotion: round(emotion_totals[emotion] / emotion_counts[emotion], 2)
                for emotion in emotion_totals
            }

        # Step 5: Get dynamic recommendation
        try:
            recommendation_text = get_recommendation_from_llm(percentage_result, avg_emotions)
        except Exception as e:
            recommendation_text = f"LLM API error: {str(e)}"

        # Step 6: Update the entry with emotion result and recommendation
        diary_entry.result = percentage_result
        diary_entry.recommendation = recommendation_text
        diary_entry.save()


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    user = request.user
    total_entries = DiaryEntry.objects.filter(user=user).count()
    return Response({
        'username': user.username,
        'email': user.email,
        'date_joined': user.date_joined,
        'account_type': user.account_type,
        'total_entries': total_entries
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def latest_result(request):
    latest_entry = (
        DiaryEntry.objects.filter(user=request.user)
        .order_by('-id')  # Changed from -date to -id for reliability
        .first()
    )
    if latest_entry is not None:
        return Response(latest_entry.result)
    else:
        return Response({'detail': 'No entries found.'}, status=404)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def latest_recommendation(request):
    latest_entry = (
        DiaryEntry.objects.filter(user=request.user)
        .order_by('-id')
        .first()
    )
    if latest_entry is not None and latest_entry.recommendation:
        return Response({"recommendation": latest_entry.recommendation})
    else:
        return Response({'detail': 'No recommendation found.'}, status=404)
    
    
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.http import HttpResponse
from registration.models import User

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_report(request):
    try:
        user = request.user

        # If user is free tier, return 403 with success: false
        if user.account_type == "free":
            return Response(
                {'success': False, 'error': 'Premium account required to download reports'},
                status=403
            )

        # If user has less than 5 entries, return success: true but no PDF
        total_entries = DiaryEntry.objects.filter(user=user).count()
        if total_entries < 1:
            return Response(
                {'success': True, 'not_enough_entries': True},
                status=200
            )

        # Generate PDF
        recommendation_entry = DiaryEntry.objects.filter(user=user).exclude(recommendation=None).order_by('-date').first()
        recommendation = recommendation_entry.recommendation if recommendation_entry else None
        assessment = get_assessment_from_llm(user)
        pdf = generate_report(user, recommendation, assessment)

        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = 'inline; filename="mental_health_report.pdf"'
        return response

    except Exception as e:
        return Response(
            {'success': False, 'error': f'Failed to generate report: {str(e)}'},
            status=500
        )
