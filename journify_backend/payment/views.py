# payment/views.py
import stripe
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from registration.models import User

stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
@csrf_exempt
def create_checkout_session(request):
    import json
    data = json.loads(request.body)
    user = request.user
    YOUR_DOMAIN = "http://localhost:5173"

    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price': data.get('priceId'),
                'quantity': 1,
            }],
            mode='payment',
            customer_email=user.email,
            success_url=f'{YOUR_DOMAIN}/payment-success?session_id={{CHECKOUT_SESSION_ID}}',
            cancel_url=f'{YOUR_DOMAIN}/payment-cancel',
            metadata={
                'user_id': user.id
            }
        )
        return JsonResponse({'id': checkout_session.id})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@login_required
def confirm_payment(request):
    session_id = request.GET.get('session_id')
    if not session_id:
        return JsonResponse({'error': 'Missing session ID'}, status=400)

    try:
        session = stripe.checkout.Session.retrieve(session_id)
        if session.payment_status == 'paid':
            user_id = session.metadata['user_id']
            user = User.objects.get(id=user_id)
            user.account_type = 'premium'
            user.save()
            return JsonResponse({'message': 'Payment successful. Account upgraded to premium.'})
        else:
            return JsonResponse({'error': 'Payment not completed yet.'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
