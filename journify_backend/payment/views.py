# payment/views.py

import stripe
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from registration.models import User

stripe.api_key = settings.STRIPE_SECRET_KEY


class CreateCheckoutSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data
        user = request.user
        YOUR_DOMAIN = "http://localhost:5173"

        try:
            print("Using priceId:", data.get('priceId'))

            # 🔧 FIX: Create a new customer for this session
            customer = stripe.Customer.create(
                email=user.email,
                name=user.username
            )

            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price': data.get('priceId'),
                    'quantity': 1,
                }],
                mode='payment',
                customer=customer.id,  # 👈 important line
                success_url=f'{YOUR_DOMAIN}/PaymentSuccess?session_id={{CHECKOUT_SESSION_ID}}',
                cancel_url=f'{YOUR_DOMAIN}/PaymentCancel',
                metadata={'user_id': user.id}
            )
            return Response({'id': checkout_session.id})
        except Exception as e:
            import traceback
            print("Stripe error:", e)
            traceback.print_exc()
            return Response({'error': str(e)}, status=400)




class ConfirmPaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        session_id = request.GET.get('session_id')
        if not session_id:
            return Response({'error': 'Missing session ID'}, status=400)

        try:
            session = stripe.checkout.Session.retrieve(session_id)
            if session.payment_status == 'paid':
                user_id = session.metadata['user_id']
                user = User.objects.get(id=user_id)
                user.account_type = 'premium'
                user.save()
                return Response({'message': 'Payment successful. Account upgraded to premium.'})
            else:
                return Response({'error': 'Payment not completed yet.'}, status=400)
        except Exception as e:
            return Response({'error': str(e)}, status=400)
