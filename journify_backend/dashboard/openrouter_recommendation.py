# recommendation system function
import os
import requests
import random

API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_CHOICES = [
    "deepseek/deepseek-r1:free"
] # model switcher

def get_recommendation_from_llm(current_emotions, avg_emotions=None):
    prompt = f"""
        You are a mental health assistant analyzing emotional patterns. Based on the data below, generate a concise, professional, and impersonal mental health recommendation. Use both current emotions and historical patterns to determine whether emotional states may relate to common mental health conditions (e.g., depression, anxiety, stress, PTSD).

        Instructions:
        - If no severe emotional flags are found, suggest general self-care strategies.
        - If there are noticeable emotional patterns (e.g., persistent sadness, fear, remorse), mention possible emotional risks in a professional tone.
        - DO NOT use "I", "we", or speak conversationally.
        - DO NOT say "I'm sorry" or "I understand".
        - Response must be factual, non-judgmental, and **3–5 lines maximum**.
        - End with **1-2 relevant resource links** (article/music).
        - Use only the provided resource links; do not create new or fictional URLs.
        - Use this example as a format guide:

        Example:
        "Consider paying attention to your emotional health. Patterns suggest elevated levels of embarrassment and remorse, which can sometimes relate to stress or mild depressive states. Mindfulness and regular self-reflection may help in balancing these feelings. If intensities increase, seeking support from a mental health professional is advised.  
        Use these resources to seek help:  
        - How to Cope with Guilt: https://www.psychologytoday.com/us/blog/what-really-happened/201405/when-you-feel-remorseful"

        Trusted mental health resources you may use:  
        Articles:  
        - Verywell Mind: https://www.verywellmind.com  
        - Healthline Mental Health: https://www.healthline.com/mental-health  
        - National Institute of Mental Health (NIMH): https://www.nimh.nih.gov  
        - Mental Health America (MHA): https://www.mhanational.org  
        - Psychology Today: https://www.psychologytoday.com/us  
        - National Alliance on Mental Illness (NAMI): https://www.nami.org  
        - MedlinePlus Mental Health and Behavior: https://medlineplus.gov/mentalhealthandbehavior.html  
        - Online-Therapy.com Blog: https://www.online-therapy.com/blog   

        Current emotional intensities: {current_emotions}
        """


    if avg_emotions:
        prompt += f"\nHistorical average emotional intensities: {avg_emotions}\n"

    payload = {
        "model": random.choice(MODEL_CHOICES),  # Random model selector
        "messages": [
            {"role": "system", "content": "You are a helpful assistant focused on mental wellness."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Journify Mental Health Recommender"
    }

    response = requests.post(API_URL, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]
