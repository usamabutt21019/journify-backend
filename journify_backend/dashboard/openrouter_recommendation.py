# recommendation system function
import os
import requests

API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.getenv("OPENROUTER_API_KEY")

def get_recommendation_from_llm(current_emotions, avg_emotions=None):
    prompt = f"""
    You are a mental health assistant analyzing emotional patterns. Based on the data below, generate a concise, professional, and impersonal mental health recommendation. Use both current emotions and historical patterns to determine whether emotional states may relate to common mental health conditions (e.g., depression, anxiety, stress, PTSD).

    Instructions:
    - If no severe emotional flags are found, suggest general self-care strategies.
    - If there are noticeable emotional patterns (e.g., persistent sadness, fear, remorse), mention possible emotional risks in a professional tone.
    - DO NOT use "I", "we", or speak conversationally.
    - DO NOT say "I'm sorry" or "I understand".
    - Response must be factual, non-judgmental, and **3–5 lines maximum**.
    - End with **2 relevant resource links** (video/article/music).
    - Use this example as a format guide:

    Example:
    Consider paying attention to your emotional health. Patterns suggest elevated levels of embarrassment and remorse, which can sometimes relate to stress or mild depressive states. Mindfulness and regular self-reflection may help in balancing these feelings. If intensities increase, seeking support from a mental health professional is advised.  
    Use these resources to seek help:  
    - Self-Compassion Guide: https://www.youtube.com/watch?v=c8Yp_5LcN-o  
    - How to Cope with Guilt: https://www.psychologytoday.com/us/blog/what-really-happened/201405/when-you-feel-remorseful

    Current emotional intensities: {current_emotions}
    """

    if avg_emotions:
        prompt += f"Historical average emotional intensities: {avg_emotions}\n"

        if avg_emotions:
            prompt += f"Historical average emotions: {avg_emotions}\n"

        prompt += "Provide advice, suggest self-care practices, and include 2 relevant resources (videos, articles, music etc). Keep it friendly."

        payload = {
            "model": "mistralai/mistral-7b-instruct:free",  # can customize later
            "messages": [
                {"role": "system", "content": "You are a helpful assistant focused on mental wellness."},
                {"role": "user", "content": prompt}
            ]
        }

        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "HTTP-Referer": "http://localhost",  # Optional, update with your domain if hosted
            "X-Title": "Journify Mental Health Recommender"
        }

        response = requests.post(API_URL, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
