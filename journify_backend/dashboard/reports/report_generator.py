# dashboard/reports/report_generator.py

import base64
import io
from datetime import date
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from django.template.loader import render_to_string
from weasyprint import HTML

from dashboard.models import DiaryEntry

from django.conf import settings
import os

import os
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['DISPLAY'] = ':0'  # For Linux/macOS, if needed

# This prevents Tkinter from being loaded
os.environ['WEASYPRINT_IMAGE_LOADERS'] = 'none'

def generate_emotion_pie_chart(emotion_data):
    fig, ax = plt.subplots()
    labels = emotion_data.keys()
    sizes = emotion_data.values()

    ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
    ax.axis('equal')

    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode('utf-8')


def generate_report(user, recommendation, assessment, entry_limit=10):
    entries = DiaryEntry.objects.filter(user=user).exclude(result=None).order_by('-date')[:entry_limit]

    # Aggregate emotion scores
    emotion_totals = {}
    for entry in entries:
        for emotion, score in entry.result.items():
            emotion_totals[emotion] = emotion_totals.get(emotion, 0) + score

    top_emotions = dict(sorted(emotion_totals.items(), key=lambda x: x[1], reverse=True)[:5])
    total_score = sum(top_emotions.values())
    percentage_emotions = {
        emotion: round((score / total_score) * 100, 2)
        for emotion, score in top_emotions.items()
    }
    logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png')

    # Prepare context
    context = {
        "username": user.get_full_name() or user.username,
        "email": user.email,
        "date_joined": user.date_joined.strftime('%B %d, %Y'),
        "entry_count": len(entries),
        "top_emotions": percentage_emotions,
        "recommendation": recommendation,
        "assessment": assessment,
        "date": date.today().strftime('%B %d, %Y'),
        "chart_base64": generate_emotion_pie_chart(percentage_emotions),
    }

    html_content = render_to_string("report_template.html", context)
    pdf_file = HTML(string=html_content).write_pdf()
    return pdf_file
