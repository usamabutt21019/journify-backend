# dashboard/openrouter_assessment.py

import os
import requests
import random
from .models import DiaryEntry

API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_CHOICES = [
    "deepseek/deepseek-r1:free"
]

def get_assessment_from_llm(user):
    entries = (
        DiaryEntry.objects.filter(user=user)
        .exclude(result=None)
        .order_by('-date')[:10]
    )

    if not entries:
        return "Not enough data to generate assessment."

    emotion_totals = {}
    for entry in entries:
        for emotion, score in entry.result.items():
            emotion_totals[emotion] = emotion_totals.get(emotion, 0) + score

    top_emotions = dict(
        sorted(emotion_totals.items(), key=lambda x: x[1], reverse=True)[:5]
    )

    total_score = sum(top_emotions.values())
    percentage_emotions = {
        emotion: round((score / total_score) * 100, 2)
        for emotion, score in top_emotions.items()
    }

    rec_entries = (
        DiaryEntry.objects.filter(user=user)
        .exclude(recommendation=None)
        .order_by('-date')[:3]
    )
    recent_recommendations = []
    for rec in rec_entries:
        if isinstance(rec.recommendation, str):
            recent_recommendations.append(rec.recommendation.strip())
        elif isinstance(rec.recommendation, dict):
            val = rec.recommendation.get("recommendation") or next(iter(rec.recommendation.values()), None)
            if val:
                recent_recommendations.append(val.strip())

    emotion_lines = "\n".join([f"- {e}: {p}%" for e, p in percentage_emotions.items()])
    recommendation_lines = "\n".join([f"{i+1}. {rec}" for i, rec in enumerate(recent_recommendations)])

    user_prompt = f"""
        You are a virtual mental health assistant. Generate a short mental health assessment based on the following emotion trends and recent recommendations. This is only for research purposes and not a clinical diagnosis.

        Top Emotions:
        {emotion_lines}

        Recent Recommendations:
        {recommendation_lines}

        Now write a gentle, human-sounding assessment paragraph like this of same length and structure strictly and also do not add any resource links in assessment:
        "Based on emotion history and recent recommendations, consider paying attention to your mental health. Your responses suggest that although you do not have to seek help for common mental health issues (i.e., depression, anxiety or stress) at this point, there are things you can do on your own to improve your mental health. You can, for example, exercise, meditate, eat well, be more mindful etc. If things are getting worse, consider reaching out to healthcare."
        """

    payload = {
        "model": random.choice(MODEL_CHOICES),
        "messages": [
            {"role": "system", "content": "You are a helpful assistant focused on mental wellness."},
            {"role": "user", "content": user_prompt}
        ]
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Journify Mental Health Assessment"
    }

    try:
        response = requests.post(API_URL, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception:
        return "Assessment generation failed: Too many requests. Please wait a few seconds and try again."
