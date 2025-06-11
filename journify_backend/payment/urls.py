# payment/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('create-checkout-session/', views.create_checkout_session, name='create-checkout-session'),
    path('confirm-payment/', views.confirm_payment, name='confirm-payment'),
]
