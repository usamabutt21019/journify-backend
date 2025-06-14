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
    resource_links = """
    1. depression, anger, loneliness, bad mood = https://www.nimh.nih.gov/health/topics/depression  
    2. guilt, remorse, sadness, shame = https://www.psychologytoday.com/us/blog/the-three-minute-therapist/202504/overcoming-remorse 
    3. mindfulness, relaxation, stress, anxiety = https://www.headspace.com/mindfulness  
    4. anxiety, aging, fear, nervousness = https://www.anxietycanada.com/podcast/robert-bateman/
    5. stress, calmness, guided meditation, bad mood = https://www.youtube.com/watch?v=ZToicYcHIOU  
    6. relaxation, calm, joy = https://open.spotify.com/playlist/37i9dQZF1DX3rxVfibe1L0  
    7. mental illness awareness, support, emotional distress = https://www.who.int/news-room/fact-sheets/detail/mental-health-strengthening-our-response  
    8. gratitude, joy, optimism, self-worth = https://www.nimh.nih.gov/about/director/messages/2024/a-year-of-reflection-and-renewal 
    9. mental health basics, self-care, optimism = https://www.helpguide.org/articles/mental-health/building-better-mental-health.htm  
    10. anger, stress, emotional overload = https://www.medicalnewstoday.com/articles/154543  
    11. stress, coping strategies, exhaustion = https://www.verywellmind.com/stress-and-health-3145086  
    12. therapy, anxiety, support, fear = https://www.verywellmind.com/therapy-7092217  
    13. emotional balance, positivity, mood = https://www.health.com/what-is-emotional-wellness-11700066  
    14. suppressed emotions, denial, realization = https://www.time.com/5163576/ignoring-your-emotions-bad-for-your-health/  
    15. stress, trauma, anxiety = https://www.camh.ca/en/health-info/mental-illness-and-addiction-index/stress  
    16. covid stress, isolation, anxiety, fear = https://www.mayoclinic.org/diseases-conditions/coronavirus/in-depth/mental-health-covid-19/art-20482731  
    17. pride, self-esteem, positivity = https://www.verywellmind.com/why-it-s-important-to-have-high-self-esteem-5094127 
    18. surprise, realization, emotional response = https://www.verywellmind.com/what-is-emotional-intelligence-2795423
    19. optimism, positivity, depression prevention = https://www.health.com/depressive-disorder-overview-7100645
    20. amusement, fun, laughter, joy = https://www.health.com/15-minutes-sun-daily-8640624
    21. anger, irritation, emotional reaction = https://www.mayoclinic.org/healthy-lifestyle/adult-health/in-depth/anger-management/art-20045434 
    22. annoyance, detachment, fatigue = https://www.health.com/anger-issues-11695975 
    23. disgust, aversion, social discomfort = https://www.nimh.nih.gov/health/statistics/social-anxiety-disorder  
    24. excitement, anticipation, positive energy = https://www.verywellmind.com/hedonic-adaptation-4156926 
    25. embarrassment, shame, awkwardness = https://www.americanscientist.org/article/embarrassment-a-form-of-social-pain
    26. admiration, inspiration, respect = https://journals.sagepub.com/doi/10.1177/21582440211006730?icid=int.sj-abstract.citing-articles.979  
    27. curiosity, motivation, desire to learn = https://www.futurelearn.com/info/courses/developing-curiosity/0/steps/154743
    28. realization, emotional clarity, mindfulness = realization, emotional clarity, mindfulness 
    29. love, addiction, attachment, caring = https://psychcentral.com/health/attachment-vs-love
    30. joy, contentment, gratitude = https://globalleadership.org/articles/leading-yourself/brene-brown-on-joy-and-gratitude/   
    32. disapproval, judgment, frustration = https://www.lawteacher.net/free-law-essays/contract-law/the-doctrine-of-frustration-contract-law-essay.php
    33. relief, recovery, minor progress = https://www.fundforeducation.at/en/small-steps-big-impact-progress-resilience-students 
    34. curiosity, childhood, playfulness = https://www.jotform.com/blog/the-productivity-of-play-how-childlike-curiosity-fuels-innovation/ 
    35. grief, mourning, loss = https://www.helpguide.org/mental-health/grief/coping-with-grief-and-loss  
    36. nervousness, social anxiety, overthinking = https://www.verywellmind.com/how-to-know-when-youre-overthinking-5077069  
    37. neutrality, calmness, emotional stability = https://www.alvalabs.io/blog/alva-guide-to-the-big-five-emotional-stability-explained  
    38. morning anxiety, restlessness = https://www.washingtonpost.com/wellness/2025/06/09/morning-anxiety-wake-up/  
    39. catastrophizing, overthinking, panic = https://www.washingtonpost.com/wellness/2025/06/08/catastrophizing-anxiety-manage-strategies/  
    40. therapy, medication, treatment options = https://www.allure.com/story/therapy-medication-mental-health-guide  
    41. joy, music therapy, positivity = https://www.youtube.com/watch?v=elB1D4EiE3A  
    42. relaxation, instrumental therapy = https://www.youtube.com/watch?&v=NECs97k_8Z4  
    43. calm, breathing, background music = https://www.youtube.com/watch?v=f0qYIdYTFcA  
    44. stress relief, mellow mood = https://www.youtube.com/watch?v=149tYQEhqvY  
    45. sadness, piano therapy, grief = https://www.youtube.com/watch?v=WGH8f3YkGBQ  
    46. relaxation, forest ambiance = https://www.youtube.com/watch?v=X2c48FxQdeE  
    47. stress management, coping = https://en.wikipedia.org/wiki/Stress_management  
    48. emotional regulation, anger control, mood = https://en.wikipedia.org/wiki/Emotional_self-regulation  
    49. mindfulness, emotional balance = https://en.wikipedia.org/wiki/Mindfulness  
    50. MBSR, chronic stress, trauma recovery = https://en.wikipedia.org/wiki/Mindfulness-based_stress_reduction  
    """

    
    prompt = f"""
        You are a mental health assistant analyzing emotional patterns. Based on the data below, generate a concise, professional, and impersonal mental health recommendation. Use both current emotions and historical patterns to determine whether emotional states may relate to common mental health conditions (e.g., depression, anxiety, stress, PTSD).

        Instructions:
        - If no severe emotional flags are found, suggest general self-care strategies.
        - If there are noticeable emotional patterns (e.g., persistent sadness, fear, remorse), mention possible emotional risks in a professional tone.
        - DO NOT use "I", "we", or speak conversationally.
        - DO NOT say "I'm sorry" or "I understand".
        - Response must be factual, non-judgmental, and **3–5 lines maximum**.
        - End with **1-2 relevant resource links** based on the emotions.
        - Use only the provided resource links; do not create new or fictional URLs.
        - Use this example as a format guide:

        Example:
        "Consider paying attention to your emotional health. Patterns suggest elevated levels of embarrassment and remorse, which can sometimes relate to stress or mild depressive states. Mindfulness and regular self-reflection may help in balancing these feelings. If intensities increase, seeking support from a mental health professional is advised.  
        Use these resources to seek help:  
        - How to Cope with Guilt: https://www.psychologytoday.com/us/blog/what-really-happened/201405/when-you-feel-remorseful"

        Available Resource Links:
        {resource_links}  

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
        "temperature": 0.5
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Journify Mental Health Recommender"
    }

    response = requests.post(API_URL, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]
